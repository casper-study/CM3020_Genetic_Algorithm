import unittest
from pathlib import Path
from modules import population, simulation, genetic_alogirthm, creature, genome
from modules.record import Record
import copy
import numpy as np


class TestGA(unittest.TestCase):
    def test_exist(self):
        # Setup
        root_path = "./outputs/test/GA"
        p = population.Population(10, 3)
        s = simulation.ThreadSimulation(8)
        generation_times = 10
        
        # Remove previous files
        path = Path(root_path)
        for pattern in ("*.urdf", "*.csv"):
            for file_path in path.glob(pattern):
                if file_path.is_file():
                    file_path.unlink()

        # First Gen
        s.eval_population(p, root_path, file_name="Gen0")

        for generation in range(1, generation_times):
            # Calculate fitness
            fits = [c.get_distance_travelled() for c in p.creatures]
            fitsmap = population.Population.get_fitness_map(fits)
            
            # Store fittest
            fittest_idx = np.argmax(fits)
            elite_ref = p.creatures[fittest_idx]
            elite = creature.Creature(len(elite_ref.dna), copy.deepcopy(elite_ref.dna), elite_ref.rng)
            Record.export_dna_csv(elite.dna, root_path, f"Gen{generation}_elite")
            
            # Select parents & Mutate
            new_generation = [elite]
            for _ in range(len(p.creatures) - 1):
                p1_idx = population.Population.select_parent(fitsmap)
                p2_idx = population.Population.select_parent(fitsmap)
                dna = genome.Genome.crossover(
                    p.creatures[p1_idx].dna, p.creatures[p2_idx].dna
                )
                dna = genome.Genome.point_mutate(dna, 0.1, 0.25)
                dna = genome.Genome.grow_mutate(dna, 0.25)
                dna = genome.Genome.shrink_mutate(dna, 0.25)
                c = creature.Creature(1, dna=dna)
                new_generation.append(c)

            p.creatures = new_generation
            
            # Simulation
            s.eval_population(p, root_path, file_name=f"Gen{generation}")

        self.assertIsNotNone(genetic_alogirthm)


if __name__ == "__main__":
    unittest.main()
