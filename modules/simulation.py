import pybullet as pb
from modules.creature import Creature
from modules.population import Population
from multiprocessing import Pool
import uuid
import time
from datetime import datetime, timezone


class Simulation:
    def __init__(self, id: int = 0) -> None:
        self.PHYSICS_CLIENT_ID = pb.connect(pb.DIRECT)
        self.id = id

    def run(self, creature: Creature, root_path: str, iterations=2400) -> None:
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
    def __init__(self, pool_size: int) -> None:
        self.pool = [Simulation(i) for i in range(pool_size)]

    def eval_population(self, population: Population, iterations: int = 2400):
        pool_args = []
        size = len(self.pool)
        n = len(population.creatures)

        for i in range(0, n, size):
            args = []
            for j in range(i, i + size):
                if j == n:
                    break

                simulation_id = j % len(self.pool)
                args.append(
                    [self.pool[simulation_id], population.creatures[j], iterations]
                )

            pool_args.append(args)

        new_creatures = []
        for args in pool_args:
            with Pool(size) as p:
                creatures = p.starmap(ThreadSimulation.execute, args)
                new_creatures.extend(creatures)

        population.creatures = new_creatures

    @staticmethod
    def execute(
        simulation: Simulation,
        creature: Creature,
        iterations: int,
        root_path: str = "./outputs",
    ) -> Creature:
        simulation.run(creature, root_path, iterations)
        return creature
