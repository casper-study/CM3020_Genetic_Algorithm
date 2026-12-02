from modules import creature


class Population:
    def __init__(self, size: int, gene_count: int) -> None:
        self.size = int
        self.creatures = [creature.Creature(gene_count) for _ in range(size)]
