import unittest
from modules.creature import Creature
from pathlib import Path


class TestCreature(unittest.TestCase):
    def test_get_flat_links(self):
        c = Creature(gene_count=4)
        links = c.get_flat_links()

        self.assertEqual(len(links), 4)

    def test_expanded_links(self):
        for _ in range(100):
            with self.subTest():
                c = Creature(gene_count=4)
                links = c.get_flat_links()
                expanded_links = c.get_expanded_links()

                self.assertLessEqual(len(links), len(expanded_links))

    def test_to_XML(self):
        c = Creature(4)
        xml_str = c.to_xml()
        file_name = "robot.urdf"

        with open(file_name, "w") as f:
            f.write(f'<?xml version="1.0"?>\n{xml_str}')

        self.assertTrue(Path(file_name).exists())

    def test_load_URDF(self):
        file_name = "robot.urdf"

        with open(file_name, "w") as f:
            self.assertIsNotNone(f)


if __name__ == "__main__":
    unittest.main()
