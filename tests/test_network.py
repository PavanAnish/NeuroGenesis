import unittest
from ai.evolution import Evolution
from ai.agent import Agent
from visualization.neural_viewer import node_positions
import pygame


class NetworkTests(unittest.TestCase):
    def test_trace_matches_library(self):
        e = Evolution()
        genome = next(iter(e.population.population.values()))
        trace = Agent(genome, e.config).trace
        for inputs in [(0.1, 0.5, 0.8), (1, 0, 0)]:
            expected = trace.network.activate(inputs)
            actual = trace.activate(inputs)
            self.assertEqual(len(actual), 2)
            for a, b in zip(actual, expected):
                self.assertAlmostEqual(a, b)
        self.assertEqual(len(e.config.genome_config.input_keys), 3)
        positions = node_positions(genome, e.config, pygame.Rect(0, 0, 500, 400))
        for a, b in genome.connections:
            self.assertIn(a, positions)
            self.assertIn(b, positions)

    def test_hidden_trace(self):
        e = Evolution()
        genome = next(iter(e.population.population.values()))
        genome.mutate_add_node(e.config.genome_config)
        trace = Agent(genome, e.config).trace
        expected = trace.network.activate([0.2, 0.6, 0.9])
        actual = trace.activate([0.2, 0.6, 0.9])
        for a, b in zip(actual, expected):
            self.assertAlmostEqual(a, b)
        self.assertTrue(any(k > 1 for k in trace.values))

    def test_disconnected_output_matches_library(self):
        e = Evolution()
        genome = next(iter(e.population.population.values()))
        for connection in genome.connections.values():
            connection.enabled = False
        trace = Agent(genome, e.config).trace
        self.assertEqual(trace.activate([0.1, 0.2, 0.3]), trace.network.activate([0.1, 0.2, 0.3]))
