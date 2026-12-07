from modules import creature
import numpy as np


class Population:
    def __init__(
        self, size: int, gene_count: int, rng: np.random.Generator | None = None
    ) -> None:
        if rng is None:
            rng = np.random.default_rng()

        self.creatures = [creature.Creature(gene_count, rng=rng) for _ in range(size)]

    @staticmethod
    def get_fitness_map(fits: list[float]) -> list[float]:
        """
        Calculate a prefix sum of fitness to present the percentage of each creature

        How it works:

        Assume there are 3 creatures and the fitnesses are [2, 1, 3].

        Now we spread those into a line - OOX### (result: [2, 3, 6], corresponding to the boundaries of the line )
        The length of each symbol represents the probability of being selected.
        For example the first creature-O, has a 2/6 chances being selected.

        Args:
            fits: A list of fitness score

        Return:
            A prefix sum list from fits
        """

        fitmap = []
        total = 0

        for f in fits:
            total = total + f
            fitmap.append(total)

        return fitmap

    @staticmethod
    def select_parent(
        fitmap: list[float], rng: np.random.Generator | None = None
    ) -> int:
        if rng is None:
            rng = np.random.default_rng()
        r = rng.random()
        finding_value = r * fitmap[-1]

        # Give a random index when fitmap[-1] is zero
        if fitmap[-1] == 0:
            finding_value = rng.integers(0, len(fitmap))

        for i in range(len(fitmap)):
            if finding_value < fitmap[i]:
                return i

        return -1
