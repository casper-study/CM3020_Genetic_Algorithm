import unittest
from modules import simulation, creature
from modules import population


class TestSimulation(unittest.TestCase):
    def test_simulation_id(self):
        s = simulation.Simulation()

        self.assertIsNotNone(s.PHYSICS_CLIENT_ID)

    def test_run(self):
        s = simulation.Simulation()
        c = creature.Creature(3)
        s.run(c, "./outputs")

        self.assertNotEqual(c.start_position, c.last_position)

    def test_distance_travelled(self):
        s = simulation.Simulation()
        c = creature.Creature(3)
        s.run(c, "./outputs")
        dist = c.get_distance_travelled()

        # print(dist)

        self.assertGreater(dist, 0)

    def test_population(self):
        p = population.Population(10, 3)
        s = simulation.Simulation()
        for c in p.creatures:
            s.run(c, "./outputs")

        distance = [c.get_distance_travelled() for c in p.creatures]
        # print(distance)

        self.assertEqual(len(distance), 10)

    def test_multiprocess(self):
        p = population.Population(5, 3)
        ts = simulation.ThreadSimulation(4)
        ts.eval_population(p)
        dists = [c.get_distance_travelled() for c in p.creatures]
        print(dists)

        self.assertEqual(len(dists), 5)


if __name__ == "__main__":
    unittest.main()
