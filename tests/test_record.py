from modules.record import Record
from modules.genome import Genome, GeneSpec
import unittest
import numpy as np

class TestRecord(unittest.TestCase):
    def test_dna_conversion(self):
        dna = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
        root_path = "./outputs/test"
        file_name = "test_dna_conversion"
        
        Record.export_dna_csv(dna, root_path, file_name)
        
        dna_from_file = Record.load_dna_csv(root_path, file_name)
        
        np.testing.assert_allclose(dna, dna_from_file)
        
    def test_gene_spec_conversion(self):
        spec = Genome.get_gene_spec()
        root_path = "./outputs/test"
        file_name = "test_gene_spec_conversion"
        Record.export_gene_spec_json(spec, root_path, file_name)
        
        spec_from_json = Record.load_gene_spec_json(root_path, file_name)
        self.assertDictEqual(spec_from_json, spec)

if __name__ == "__main__":
    unittest.main()