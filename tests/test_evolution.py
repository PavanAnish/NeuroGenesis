import tempfile
import unittest
from ai.evolution import Evolution


class EvolutionTests(unittest.TestCase):
    def test_generation_and_checkpoint(self):
        e = Evolution(seed=3, objects=1)
        self.assertEqual(len(e.population.population), 50)
        stats = e.run_generation()
        self.assertEqual(e.population.generation, 1)
        self.assertTrue(stats.species)
        self.assertEqual(stats.objects, 50)
        self.assertEqual(len(e.archive[0]), 50)
        with tempfile.TemporaryDirectory() as d:
            e.save(d)
            saved_best = e.best_ever
            expected = e.run_generation().as_dict()
            restored = Evolution.load(d)
            self.assertEqual(restored.population.generation, 1)
            self.assertEqual(restored.best_ever, saved_best)
            actual = restored.run_generation().as_dict()
            self.assertEqual(actual, expected)
            self.assertEqual(restored.population.generation, 2)

    def test_repeatable_evaluation(self):
        e = Evolution(seed=10, objects=2)
        g = next(iter(e.population.population.values()))
        self.assertEqual(e.evaluate(g), e.evaluate(g))

    def test_missing_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                Evolution.load(d)
