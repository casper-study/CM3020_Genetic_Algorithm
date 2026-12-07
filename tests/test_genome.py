import unittest
import numpy as np
from modules.genome import Genome
import re


class TestRandomGene(unittest.TestCase):
    def test_get_values(self):
        gene = Genome.get_random_gene(10)

        self.assertIsNotNone(gene)

    def test_get_correct_length(self):
        for length in [1, 5, 16]:  # [lower bound, normal value, upper bound]
            with self.subTest(length=length):
                gene = Genome.get_random_gene(length)

                self.assertEqual(len(gene), length)

    def test_return_type(self):
        gene = Genome.get_random_gene(10)

        self.assertIsInstance(gene, np.ndarray)


class TestRandomGenome(unittest.TestCase):
    def test_get_values(self):
        genome = Genome.get_random_genome(10, 10)

        self.assertIsNotNone(genome)


class TestGeneSpec(unittest.TestCase):
    def test_ind_attribute(self):
        spec = Genome.get_gene_spec()
        self.assertIsNotNone(spec["link-length"]["ind"])

    def test_scale_attribute(self):
        spec = Genome.get_gene_spec()
        self.assertIsNotNone(spec["link-length"]["scale"])


# General tests for remaining features
class TestGenome(unittest.TestCase):
    def test_gene_to_dict(self):
        spec = Genome.get_gene_spec()
        gene = Genome.get_random_gene(len(spec))

        gene_dict = Genome.gene_to_dict(gene, spec)
        for key in spec.keys():
            with self.subTest():
                self.assertIn(key, gene_dict)

    def test_genome_to_dict(self):
        spec = Genome.get_gene_spec()
        dna = Genome.get_random_genome(len(spec), 3)

        genome_dicts = Genome.genome_to_dicts(dna, spec)
        for gene in genome_dicts:
            for key in spec.keys():
                with self.subTest():
                    self.assertIn(key, gene)

    def test_to_URDFLinks(self):
        spec = Genome.get_gene_spec()
        dna = Genome.get_random_genome(len(spec), 10)
        genome_dicts = Genome.genome_to_dicts(dna, spec)

        links = Genome.to_URDFLinks(genome_dicts)

        self.assertEqual(len(links), 10)

    def test_expand_URDFLinks(self):
        gene = Genome.get_random_gene(17)
        dna = Genome.get_random_genome(len(gene), 10)
        dna_dicts = Genome.genome_to_dicts(dna)
        links = Genome.to_URDFLinks(dna_dicts)

        expand_links = Genome.expand_URDFLinks(links[0], links)

        compiled_re = re.compile(r"\d+_\d+")
        for link in expand_links:
            with self.subTest():
                self.assertRegex(link.name, compiled_re)

    def test_crossover(self):
        g1 = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        g2 = np.array([[10, 11, 12], [13, 14, 15], [16, 17, 18]])

        g3 = Genome.crossover(g1, g2)

        self.assertEqual(len(g1), len(g3))

    def test_point_mutate(self):
        g = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
        g_m = Genome.point_mutate(g, 0.5, 0.25)

        self.assertEqual(len(g), len(g_m))
    
    def test_point_mutate_boundry(self):
        g = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
        g_m = Genome.point_mutate(g, 1.0, 1.0)
        
        for i in range(len(g_m)):
            for j in range(len(g_m[i])):
                with self.subTest(i=i, j=j):
                    self.assertGreaterEqual(g_m[i][j], 0)
                    self.assertLessEqual(g_m[i][j], 1)

    def test_shrink_mutate(self):
        g = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
        g_m = Genome.shrink_mutate(g, 0.5)

        self.assertGreaterEqual(len(g), len(g_m))

    def test_grow_mutate(self):
        g = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
        g_m = Genome.grow_mutate(g, 0.5)

        self.assertLessEqual(len(g), len(g_m))


if __name__ == "__main__":
    unittest.main()
