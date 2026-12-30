import unittest
from ai.fitness import Fitness
from game.environment import Environment


class FitnessTests(unittest.TestCase):
    def test_rewards_and_costs(self):
        env = Environment()
        f = Fitness()
        baseline = f.calculate(env)
        env.catches = 1
        self.assertGreater(f.calculate(env), baseline)
        before = f.calculate(env)
        env.misses = 1
        self.assertLess(f.calculate(env), before)
        before = f.calculate(env)
        env.distance = 100
        env.inactive_steps = 10
        self.assertLess(f.calculate(env), before)
