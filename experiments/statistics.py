from dataclasses import dataclass, asdict


@dataclass
class GenerationStats:
    generation: int
    best: float
    average: float
    best_ever: float
    species: dict
    catches: int
    objects: int

    def as_dict(self):
        return asdict(self)
