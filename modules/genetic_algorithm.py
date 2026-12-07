from . import Record, Population, ThreadSimulation, Creature, Genome
import numpy as np
from typing import TypedDict, NotRequired

GAConfig = TypedDict(
    "GAConfig",
    {
        # Algorithm parameters
        "iterations": int,
        "population_size": int,
        "gene_count": int,
        "generation_times": int,
        "Multithread_size": int,
        "best_dna_amount": int,
        "point_mutate_rate": float,
        "point_mutate_amount": float,
        "grow_mutate_rate": float,
        "shrink_mutate_rate": float,
        
        # RNG
        "seed": int,
        
        # File storage
        "save_each_generation": bool,
        "each_generation_path": NotRequired[str],
        "each_generation_file_name": NotRequired[str],
    }
)

class GeneticAlgorithm:
    def __init__(self, config_path: str, config_name: str) -> None:
        config = Record.load_GA_config_json(config_path, config_name)
        self._load_config(config)
        self._setup()
    
    def execute(self, root_path: str, file_name: str) -> None:
        if self.save_gen:
            gen = 0
            gen_file_name = f"{self.gen_file_name}_Gen{gen}"
        else:
            gen_file_name = None
        
        # First Gen
        self.multiSim.eval_population(self.pop, self.gen_path, self.iterations, gen_file_name)
        top_creatures = self._save_best_n([], self.pop.creatures)
        
        # Remaining Gen
        for generation in range(1, self.generation_times):
            gen = generation
            self.pop.creatures = self.evolve()
            self.multiSim.eval_population(self.pop, self.gen_path, self.iterations, gen_file_name)
            top_creatures = self._save_best_n(top_creatures, self.pop.creatures)
            
        # Export top creatures
        idx = 1
        for c in top_creatures:
            Record.export_dna_csv(c.dna, root_path, f"{file_name}_top{idx}_{c.get_distance_travelled():.2f}")
            idx += 1

    def evolve(self) -> list[Creature]:
        # Calculate fitness
        fits = [c.get_distance_travelled() for c in self.pop.creatures]
        fitsmap = Population.get_fitness_map(fits)
        
        # Store elite
        fittest_idx = np.argmax(fits)
        elite_ref = self.pop.creatures[fittest_idx]
        elite = Creature(len(elite_ref.dna), elite_ref.dna.copy(), elite_ref.rng)
        
        # Select parents & Mutate
        new_generation = [elite]
        for _ in range(len(self.pop.creatures) - 1):
            p1_idx = Population.select_parent(fitsmap, self.rng)
            p2_idx = Population.select_parent(fitsmap, self.rng)
            dna = Genome.crossover(
                self.pop.creatures[p1_idx].dna, self.pop.creatures[p2_idx].dna, self.rng
            )
            dna = Genome.point_mutate(dna, 0.1, 0.25, self.rng)
            dna = Genome.grow_mutate(dna, 0.25, self.rng)
            dna = Genome.shrink_mutate(dna, 0.25, self.rng)
            c = Creature(1, dna, self.rng)
            new_generation.append(c)
        
        return new_generation
    
    def _load_config(self, config: GAConfig):
        self.iterations = config["iterations"]
        self.population_size = config["population_size"]
        self.gene_count = config["gene_count"]
        self.generation_times = config["generation_times"]
        self.Multithread_size = config["Multithread_size"]
        self.best_dna_amount = config["best_dna_amount"]
        self.point_mutate_rate = config["point_mutate_rate"]
        self.point_mutate_amount = config["point_mutate_amount"]
        self.grow_mutate_rate = config["grow_mutate_rate"]
        self.shrink_mutate_rate = config["shrink_mutate_rate"]
        
        self.rng = np.random.default_rng(config["seed"])
        
        self.save_gen = config["save_each_generation"]
        self.gen_path = config.get("each_generation_path", "")
        self.gen_file_name = config.get("each_generation_file_name", "")
    
    def _setup(self):
        self.pop = Population(self.population_size, self.gene_count, self.rng)
        self.multiSim = ThreadSimulation(self.Multithread_size, self.best_dna_amount)
        
    def _save_best_n(self, top_n: list[Creature], new_creatures: list[Creature]) -> list[Creature]:
        raise NotImplementedError