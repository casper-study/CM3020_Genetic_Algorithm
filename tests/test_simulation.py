import unittest
from modules import simulation, creature
import os


class TestSimulation(unittest.TestCase):
    def test_simulation_id(self):
        s = simulation.Simulation()

        self.assertIsNotNone(s.PHYSICS_CLIENT_ID)

    def test_run(self):
        s = simulation.Simulation()
        c = creature.Creature(3)
        s.run_creature(c, "./outputs")

        self.assertNotEqual(c.start_position, c.last_position)


if __name__ == "__main__":
    unittest.main()
