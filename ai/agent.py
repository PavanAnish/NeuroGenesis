from ai.network_trace import NetworkTrace
from game.environment import WIDTH, HEIGHT


class Agent:
    def __init__(self, genome, config):
        self.trace = NetworkTrace(genome, config)

    def action(self, env):
        inputs = (env.ball.x / WIDTH, max(0, min(1, env.ball.y / HEIGHT)),
                  env.paddle.center / WIDTH)
        left, right = self.trace.activate(inputs)
        return max(-1, min(1, right - left))
