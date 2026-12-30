import copy
import pickle
import random
from pathlib import Path
import neat
import numpy as np
from ai.agent import Agent
from ai.fitness import Fitness
from game.environment import Environment
from experiments.statistics import GenerationStats

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / 'config-feedforward'


def load_config():
    return neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                       neat.DefaultSpeciesSet, neat.DefaultStagnation, str(CONFIG))


class Evolution:
    def __init__(self, seed=42, objects=8, fitness=None):
        self.seed, self.objects = seed, objects
        self.fitness = fitness or Fitness()
        self.config = load_config()
        random.seed(seed)
        self.population = neat.Population(self.config)
        self.history = []
        self.best = None
        self.best_ever = float('-inf')
        self.last_genomes = []
        self.pending = {}
        self.archive = []
        self.finished = False

    def evaluate(self, genome):
        agent = Agent(genome, self.config)
        env = Environment(self.seed)
        # All genomes receive the same ordered sequence of objects.
        while env.total < self.objects:
            env.step(agent.action(env))
        return self.fitness.calculate(env), env.catches, env.total

    def start_generation(self):
        self.pending = {}
        return list(self.population.population.items())

    def evaluate_one(self, key, genome):
        self.pending[key] = self.evaluate(genome)

    def finish_generation(self):
        genomes = list(self.population.population.items())
        if len(self.pending) != len(genomes):
            raise ValueError("Evaluate every genome before reproduction")
        for key, genome in genomes:
            genome.fitness = self.pending[key][0]
        self.last_genomes = [g for _, g in sorted(genomes, key=lambda p: p[1].fitness, reverse=True)]
        winner = self.last_genomes[0]
        if winner.fitness > self.best_ever:
            self.best_ever = winner.fitness
            self.best = winner
        species = {sid: {'size': len(s.members),
                         'fitness': sum(g.fitness for g in s.members.values()) / len(s.members)}
                   for sid, s in self.population.species.species.items() if s.members}
        values = [g.fitness for _, g in genomes]
        stats = GenerationStats(self.population.generation, max(values), float(np.mean(values)),
                                self.best_ever, species, sum(v[1] for v in self.pending.values()),
                                sum(v[2] for v in self.pending.values()))
        self.history.append(stats)
        self.archive.append(copy.deepcopy(self.last_genomes))
        # Use the library's reproduction, stagnation and speciation through Population.run.
        def assign(items, config):
            for key, genome in items:
                genome.fitness = self.pending[key][0]
        self.population.run(assign, 1)
        self.finished = (not self.config.no_fitness_termination
                         and stats.best >= self.config.fitness_threshold)
        self.pending = {}
        return stats

    def run_generation(self):
        for key, genome in self.start_generation():
            self.evaluate_one(key, genome)
        return self.finish_generation()

    def save(self, directory):
        # Only fixed, application-owned paths are accepted by the UI.
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / 'population.pkl').open('wb') as f:
            pickle.dump((self, random.getstate()), f)
        with (directory / 'best.pkl').open('wb') as f:
            pickle.dump(self.best, f)

    @classmethod
    def load(cls, directory):
        path = Path(directory) / 'population.pkl'
        if not path.is_file():
            raise ValueError(f"No local checkpoint at {path}")
        try:
            with path.open('rb') as f:
                obj, state = pickle.load(f)
            if not isinstance(obj, cls):
                raise ValueError("Incompatible checkpoint")
            random.setstate(state)
            return obj
        except (OSError, ValueError, TypeError, EOFError, pickle.UnpicklingError, ImportError) as exc:
            raise ValueError(f"Cannot load local checkpoint: {exc}") from exc
