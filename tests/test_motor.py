import unittest
from modules import creature


class TestMotor(unittest.TestCase):
    def test_motor_exist(self):
        m = creature.Motor(0.3, 0.1, 0.1)
        self.assertIsNotNone(m)

    def test_pluse_motor_output(self):
        m = creature.Motor(0, 0.1, 0.1)

        for _ in range(100):
            with self.subTest():
                output = m.get_output()
                self.assertTrue(output == m.amp or output == 0)

    def test_sine_motor_output(self):
        m = creature.Motor(1, 0.1, 0.1)

        for _ in range(100):
            with self.subTest():
                output = m.get_output()
                self.assertTrue(output >= -m.amp and output <= m.amp)

    def test_motors_amount(self):
        c = creature.Creature(4)
        n = len(c.get_expanded_links())

        self.assertEqual(n - 1, len(c.get_motors()))


if __name__ == "__main__":
    unittest.main()
