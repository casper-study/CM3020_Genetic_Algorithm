import pybullet as pb
from modules.creature import Creature
import time
from datetime import datetime, timezone


class Simulation:
    def __init__(self) -> None:
        self.PHYSICS_CLIENT_ID = pb.connect(pb.DIRECT)

    def run_creature(self, creature: Creature, root_path: str, iterations=2400) -> None:
        """
        Execute an simulation of a creature within specific iterations.

        Args:
            creature: A
            root_path: Where will the urdf file be saved
            iterations: How many iterations will run this execution. Default by 2400.
        """

        pb.resetSimulation(self.PHYSICS_CLIENT_ID)
        pb.setGravity(0, 0, -10, self.PHYSICS_CLIENT_ID)

        dt_utc = datetime.fromtimestamp(time.time(), tz=timezone.utc)
        dt_formatted = dt_utc.strftime("%Y%m%d_%H%M%S")
        path = f"{root_path}/{dt_formatted}.urdf"
        creature.to_urdf(path)

        c_id = pb.loadURDF(path, physicsClientId=self.PHYSICS_CLIENT_ID)
        for step in range(iterations):
            pb.stepSimulation(physicsClientId=self.PHYSICS_CLIENT_ID)

            if step % 24 == 0:
                self._update_motors(c_id, creature)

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
