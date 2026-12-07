from modules.record import Record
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

if __name__ == "__main__":
    unittest.main()