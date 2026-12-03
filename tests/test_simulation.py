import unittest
from modules import simulation, creature
from modules import population
from pathlib import Path


class TestSimulation(unittest.TestCase):
    def test_simulation_id(self):
        s = simulation.Simulation()

        self.assertIsNotNone(s.PHYSICS_CLIENT_ID)

    def test_run(self):
        s = simulation.Simulation()
        c = creature.Creature(3)
        s.run(c, "./outputs/test", file_name="test_simulation_run")

        self.assertNotEqual(c.start_position, c.last_position)

    def test_distance_travelled(self):
        s = simulation.Simulation()
        c = creature.Creature(3)
        s.run(c, "./outputs/test", file_name="test_distance_travelled")
        dist = c.get_distance_travelled()

        # print(dist)

        self.assertGreater(dist, 0)

    def test_population(self):
        p = population.Population(10, 3)
        s = simulation.Simulation()

        id = 0
        for c in p.creatures:
            s.run(c, "./outputs/test", file_name=str(id))
            id += 1

        distance = [c.get_distance_travelled() for c in p.creatures]
        # print(distance)

        self.assertEqual(len(distance), 10)

    def test_multiprocess(self):
        # Remove previous files
        path = Path("./outputs/test")
        for file_path in path.glob("test_multiprocess_*.urdf"):
            if file_path.is_file():
                file_path.unlink()

        p = population.Population(5, 3)
        ts = simulation.ThreadSimulation(4, root_path="./outputs/test")

        ts.eval_population(p, file_name="test_multiprocess")
        dists = [c.get_distance_travelled() for c in p.creatures]
        print(dists)

        self.assertEqual(len(dists), 5)


if __name__ == "__main__":
    unittest.main()
