import pybullet as pb
from modules.creature import Creature
from modules.population import Population
from multiprocessing import Pool
import sys
from pathlib import Path
import uuid
import time
from datetime import datetime, timezone


class Simulation:
    def __init__(self, id: int = 0) -> None:
        self.PHYSICS_CLIENT_ID = pb.connect(pb.DIRECT)
        self.id = id

    def run(
        self,
        creature: Creature,
        root_path: str,
        iterations=2400,
        file_name: str | None = None,
    ) -> None:
        """
        Execute an simulation of a creature within specific iterations.

        Args:
            creature: A
            root_path: Where will the urdf file be saved
            iterations: How many iterations will run this execution. Default by 2400.
        """
        p_id = self.PHYSICS_CLIENT_ID

        # Setup simulation environment
        pb.resetSimulation(p_id)
        pb.setPhysicsEngineParameter(enableFileCaching=0, physicsClientId=p_id)
        pb.setGravity(0, 0, -10, p_id)

        floor_shpae = pb.createCollisionShape(pb.GEOM_PLANE, physicsClientId=p_id)
        floor = pb.createMultiBody(floor_shpae, floor_shpae, physicsClientId=p_id)

        # File generation
        if file_name is not None:
            path = f"{root_path}/{file_name}.urdf"
        else:
            dt_utc = datetime.fromtimestamp(time.time(), tz=timezone.utc)
            dt_formatted = dt_utc.strftime("%Y%m%d_%H%M%S")
            uid = uuid.uuid4().hex[:8]
            path = f"{root_path}/{dt_formatted}_{uid}.urdf"
        creature.to_urdf(path)

        # Setup creature
        c_id = pb.loadURDF(path, physicsClientId=p_id)
        pb.resetBasePositionAndOrientation(c_id, [0, 0, 3], [0, 0, 0, 1], p_id)

        position, orientation = pb.getBasePositionAndOrientation(
            c_id, self.PHYSICS_CLIENT_ID
        )
        creature.update_position(position)

        # Simulation
        for step in range(iterations):
            pb.stepSimulation(physicsClientId=p_id)

            if step % 24 == 0:
                self._update_motors(c_id, creature)

            # Use this if the score system need to process path
            # position, orientation = pb.getBasePositionAndOrientation(
            #     c_id, self.PHYSICS_CLIENT_ID
            # )
            # creature.update_position(position)

        position, orientation = pb.getBasePositionAndOrientation(
            c_id, self.PHYSICS_CLIENT_ID
        )
        creature.update_position(position)

    def _update_motors(self, c_id: int, creature: Creature) -> None:
        """
        Args:
            c_id: This is the creature id in the physic engine
            create: The creature you want to update
        """

        for j_id in range(pb.getNumJoints(c_id, self.PHYSICS_CLIENT_ID)):
            m = creature.get_motors()[j_id]

            pb.setJointMotorControl2(
                c_id,
                j_id,
                controlMode=pb.VELOCITY_CONTROL,
                targetVelocity=m.get_output(),
                force=5,
                physicsClientId=self.PHYSICS_CLIENT_ID,
            )


class ThreadSimulation:
    """
    Multi-threads method of Simulation.
    Note that this class only works in Linux.

    In Linux, this class will save urdf files in "/dev/shm" during the execution.
    After the simulation, it will dump a number of top performance urdf files into the given path
    """

    def __init__(
        self,
        pool_size: int,
        root_path: str = "./outputs",
        best_urdf_amount: int = 5,
    ) -> None:
        """
        Args:
            pool_size: Decide the maxinum amount of simulations will run in the same time
            root_path: A directory path that save all the urdf files. By default, it will save at "./outputs"
            best_urdf_amount: Decide the maxinum amount of urdf files will be saved based on the score. By default, it will save 5 files.
        """

        self.pool = [Simulation(i) for i in range(pool_size)]
        self.root_path = root_path
        self.best_urdf_amount = best_urdf_amount
        self.is_linux = sys.platform.startswith("linux")
        if not self.is_linux:
            raise RuntimeError("ThreadSimulation is only supported on Linux (or WSL).")

        # Make sure directory is exist
        Path(self.root_path).mkdir(parents=True, exist_ok=True)

    def eval_population(
        self,
        population: Population,
        iterations: int = 2400,
        file_name: str | None = None,
    ):
        pool_args = []
        size = len(self.pool)
        n = len(population.creatures)

        # Distribute the simluations
        for i in range(0, n, size):
            args = []
            for j in range(i, i + size):
                if j == n:
                    break

                simulation_id = j % len(self.pool)
                args.append(
                    [
                        self.pool[simulation_id],
                        population.creatures[j],
                        "/dev/shm",
                        iterations,
                        f"temp_{simulation_id}",
                    ]
                )

            pool_args.append(args)

        # Create map between simulation and arguments
        # And execute the simulations
        new_creatures = []
        for args in pool_args:
            with Pool(size) as p:
                creatures = p.starmap(ThreadSimulation.execute, args)
                new_creatures.extend(creatures)

        population.creatures = new_creatures

        # Save files to root path
        if self.is_linux:
            best_creatures = sorted(
                new_creatures, key=lambda c: c.get_distance_travelled(), reverse=True
            )[: self.best_urdf_amount]

            idx = 0
            for c in best_creatures:
                dist = c.get_distance_travelled()
                path = f"{self.root_path}/{file_name}_{idx}_{dist:.2f}.urdf"
                c.to_urdf(path)
                idx += 1

    @staticmethod
    def execute(
        simulation: Simulation,
        creature: Creature,
        root_path: str,
        iterations: int,
        file_name: str,
    ) -> Creature:
        simulation.run(creature, root_path, iterations, file_name)
        return creature
