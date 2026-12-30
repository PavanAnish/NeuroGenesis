import random
from game.paddle import Paddle
from game.falling_object import FallingObject
from game.collision import caught

WIDTH, HEIGHT = 800, 600
DT = 1 / 60


class Environment:
    def __init__(self, seed=0, speed=240):
        self.seed, self.speed = seed, speed
        self.reset()

    def reset(self):
        self.rng = random.Random(self.seed)
        self.paddle = Paddle()
        self.catches = self.misses = self.steps = 0
        self.distance = 0.0
        self.position_quality = 0.0
        self.inactive_steps = 0
        self.ball = self.spawn()

    def spawn(self):
        return FallingObject(self.rng.uniform(12, WIDTH-12), speed=self.speed)

    def step(self, direction, dt=DT):
        old = self.paddle.x
        self.paddle.move(direction, dt)
        self.distance += abs(self.paddle.x-old)
        if (self.ball.y > 350 and abs(self.ball.x-self.paddle.center) > self.paddle.width/2 + self.ball.radius
                and abs(self.paddle.x-old) < 0.01):
            self.inactive_steps += 1
        self.ball.update(dt)
        self.steps += 1
        event = None
        if caught(self.ball, self.paddle):
            self.catches += 1
            event = 'catch'
        elif self.ball.y - self.ball.radius > HEIGHT:
            self.misses += 1
            event = 'miss'
        if event:
            self.position_quality += max(0, 1-abs(self.ball.x-self.paddle.center)/WIDTH)
            self.ball = self.spawn()
        return event

    @property
    def total(self):
        return self.catches + self.misses

    @property
    def score(self):
        return self.catches * 10 - self.misses * 5

    @property
    def catch_rate(self):
        return self.catches / self.total if self.total else 0
