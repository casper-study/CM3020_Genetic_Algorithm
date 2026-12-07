import unittest
from modules import Simulation, Creature, ThreadSimulation, Population
from pathlib import Path


class TestSimulation(unittest.TestCase):
    def test_simulation_id(self):
        s = Simulation()

        self.assertIsNotNone(s.PHYSICS_CLIENT_ID)

    def test_run(self):
        s = Simulation()
        c = Creature(3)
        s.run(c, "./outputs/test", file_name="test_simulation_run")

        self.assertNotEqual(c.start_position, c.last_position)

    def test_distance_travelled(self):
        s = Simulation()
        c = Creature(3)
        s.run(c, "./outputs/test", file_name="test_distance_travelled")
        dist = c.get_distance_travelled()

        self.assertGreater(dist, 0)

    def test_population(self):
        p = Population(10, 3)
        s = Simulation()

        id = 0
        for c in p.creatures:
            s.run(c, "./outputs/test", file_name=str(id))
            id += 1

        distance = [c.get_distance_travelled() for c in p.creatures]

        self.assertEqual(len(distance), 10)

    def test_multiprocess(self):
        # Remove previous files
        path = Path("./outputs/test")
        for file_path in path.glob("test_multiprocess_*.csv"):
            if file_path.is_file():
                file_path.unlink()

        p = Population(5, 3)
        ts = ThreadSimulation(4)

        ts.eval_population(p, root_path="./outputs/test", file_name="test_multiprocess")
        dists = [c.get_distance_travelled() for c in p.creatures]

        self.assertEqual(len(dists), 5)


if __name__ == "__main__":
    unittest.main()
