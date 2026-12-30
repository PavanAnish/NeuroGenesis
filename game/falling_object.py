from dataclasses import dataclass


@dataclass
class FallingObject:
    x: float
    y: float = -12
    radius: int = 12
    speed: float = 240

    def update(self, dt):
        self.y += self.speed * dt
