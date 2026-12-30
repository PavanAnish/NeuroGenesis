from dataclasses import dataclass


@dataclass
class Fitness:
    catch: float = 10
    miss: float = 5
    movement: float = 0.002
    consistency: float = 2
    positioning: float = 0.5
    inactivity: float = 0.001

    def calculate(self, env):
        # A bounded catch-rate bonus rewards consistency after real encounters.
        return (self.catch * env.catches - self.miss * env.misses
                - self.movement * env.distance
                + self.consistency * env.catch_rate
                + self.positioning * env.position_quality
                - self.inactivity * env.inactive_steps)
