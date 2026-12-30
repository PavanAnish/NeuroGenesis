from dataclasses import dataclass


@dataclass
class Paddle:
    x: float = 345
    width: int = 110
    height: int = 16
    speed: float = 360
    y: int = 560
    screen_width: int = 800

    def move(self, direction, dt):
        self.x = max(0, min(self.screen_width - self.width,
                            self.x + max(-1, min(1, direction)) * self.speed * dt))

    @property
    def center(self):
        return self.x + self.width / 2
