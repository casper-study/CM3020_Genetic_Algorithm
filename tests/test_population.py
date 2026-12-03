import unittest
import numpy as np
from modules import population


class TestPopulation(unittest.TestCase):
    def test_creatures_amount(self):
        p = population.Population(10, 4)

        self.assertEqual(len(p.creatures), 10)


class TestWheelSelection(unittest.TestCase):
    def test_fitness_map(self):
        fits = [2.5, 1.2, 3.4]
        want = [2.5, 3.7, 7.1]

        fitmap = population.Population.get_fitness_map(fits)

        self.assertEqual(fitmap, want)

    def test_select_parent(self):
        fits = [2.5, 1.2, 3.4]
        fitmap = population.Population.get_fitness_map(fits)

        p_id = population.Population.select_parent(fitmap)

        self.assertLessEqual(p_id, len(fits))


if __name__ == "__main__":
    unittest.main()
