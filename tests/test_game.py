import unittest
from game.environment import Environment, DT
from game.paddle import Paddle


class GameTests(unittest.TestCase):
    def test_bounds(self):
        p = Paddle()
        p.move(-1, 100)
        self.assertEqual(p.x, 0)
        p.move(1, 100)
        self.assertEqual(p.x, 690)

    def test_spawn_and_reset(self):
        e = Environment(7)
        x = e.ball.x
        self.assertTrue(12 <= x <= 788)
        e.step(0)
        self.assertAlmostEqual(e.ball.y, -12 + 240 * DT)
        e.reset()
        self.assertEqual(e.ball.x, x)
        self.assertEqual(e.steps, 0)

    def test_catch_miss(self):
        e = Environment()
        e.ball.x = e.paddle.center
        e.ball.y = 555
        self.assertEqual(e.step(0), 'catch')
        e.ball.x = 12
        e.ball.y = 620
        self.assertEqual(e.step(0), 'miss')
        self.assertEqual(e.total, 2)
