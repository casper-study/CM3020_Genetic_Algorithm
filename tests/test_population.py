import unittest
from modules import population


class TestPopulation(unittest.TestCase):
    def test_creatures_amount(self):
        p = population.Population(10, 4)

        self.assertEqual(len(p.creatures), 10)


if __name__ == "__main__":
    unittest.main()
