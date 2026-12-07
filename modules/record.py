from pathlib import Path
from modules.genome import GenomeArray

DNA_PATH = "./outputs/dna"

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
    def write_dna(dna: GenomeArray, file_name: str) -> None:
        with open(f"{DNA_PATH}/{file_name}.csv", "w", encoding="utf-8") as f:
            for gene in dna:
                f.write(f"{", ".join(gene)}\n")
                
    @staticmethod
    def get_dna(file_name: str) -> GenomeArray:
        dna = []
        with open(f"{DNA_PATH}/{file_name}.csv", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                
                if line:
                    gene = [float(value) for value in line.split(",")]
                    dna.append(gene)
                    
        return dna # type: ignore
