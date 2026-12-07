from pathlib import Path
from modules.genome import GenomeArray
import numpy as np

class Record:
    def __init__(self, path: str, config: dict):
        self.config = config

        self._establish_files()

    def _establish_files(self) -> str:
        return ""

    def write(
        self,
        generation: int,
        best_fitness: float,
        mean_fitness: float,
        median_fitness: float,
        worst_fitness: float,
        std_fitness: float,
        elapsed_time_ms: int,
    ) -> None:
        pass
    
    @staticmethod
    def export_urdf(content: str, root_path: str, file_name: str) -> None:
        Path(root_path).mkdir(parents=True, exist_ok=True)
        
        with open(f"{root_path}/{file_name}.urdf", "w", encoding="utf-8") as f:
            f.write(content)
    
    @staticmethod
    def export_dna_csv(dna: GenomeArray, root_path: str, file_name: str) -> None:
        Path(root_path).mkdir(parents=True, exist_ok=True)
        
        with open(f"{root_path}/{file_name}.csv", "w", encoding="utf-8") as f:
            for gene in dna:                
                line = ", ".join(str(value) for value in gene) + "\n"
                f.write(line)
                
    @staticmethod
    def load_dna_csv(root_path: str, file_name: str) -> GenomeArray:
        dna = []
        with open(f"{root_path}/{file_name}.csv", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                
                if line:
                    gene = [float(value) for value in line.split(",")]
                    dna.append(gene)
                    
        return np.array(dna, dtype=np.float64)
