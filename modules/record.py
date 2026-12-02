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
