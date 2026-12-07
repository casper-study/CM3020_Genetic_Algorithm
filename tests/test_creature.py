import unittest
from modules import creature
from pathlib import Path


class TestCreature(unittest.TestCase):
    def test_get_flat_links(self):
        c = creature.Creature(gene_count=4)
        links = c.get_flat_links()

        self.assertEqual(len(links), 4)

    def test_expanded_links(self):
        for _ in range(100):
            with self.subTest():
                c = creature.Creature(gene_count=4)
                links = c.get_flat_links()
                expanded_links = c.get_expanded_links()

                self.assertLessEqual(len(links), len(expanded_links))

    def test_to_XML(self):
        c = creature.Creature(4)
        file_path = "./outputs/test/test_to_XML.urdf"
        xml_str = c.to_urdf(file_path)

        self.assertTrue(Path(file_path).exists())

    def test_load_URDF(self):
        file_path = "./outputs/test/test_load_URDF.urdf"

        with open(file_path, "w", encoding="utf-8") as f:
            self.assertIsNotNone(f)


if __name__ == "__main__":
    unittest.main()
