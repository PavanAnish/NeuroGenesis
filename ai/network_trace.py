import neat


class NetworkTrace:
    """Replay neat-python's feedforward node evaluations, retaining intermediate values."""
    def __init__(self, genome, config):
        self.network = neat.nn.FeedForwardNetwork.create(genome, config)
        self.values = {}

    def activate(self, inputs):
        net = self.network
        if len(inputs) != len(net.input_nodes):
            raise ValueError("Incorrect input count")
        # neat-python initializes disconnected outputs to zero and leaves them
        # untouched when no feedforward layer reaches them.
        values = dict.fromkeys(net.output_nodes, 0.0)
        values.update(zip(net.input_nodes, inputs))
        for node, activation, aggregation, bias, response, links in net.node_evals:
            values[node] = activation(bias + response * aggregation(
                [values[source] * weight for source, weight in links]))
        self.values = values
        return [values[node] for node in net.output_nodes]
