# NEAT Evolution Lab

A local, interactive Python laboratory for watching neural networks evolve to catch falling objects. Fifty genomes play repeatable episodes. The game and viewer show one selected agent at a time.

## Setup

Use Python 3.9–3.12 on macOS. From this directory run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

The window opens paused. Press Space or click Start to evaluate generations. The left panel shows the selected agent playing. The right panel shows its genome and live activations. Fitness history appears after the first generation. Evaluation may take a moment at higher speeds.

## Controls

| Control | Action |
| --- | --- |
| Space | Start or pause evolution |
| R | Reset evolution with the same seed |
| [ and ] | Select previous or next agent |
| B / N | Select the best recorded agent / a random agent |
| G / H | Browse earlier or later recorded generations |
| W / V | Toggle weight labels / activation display and signal markers |
| T | Show latest species sizes and mean fitness, scroll with the mouse wheel |
| M | Toggle human game testing |
| A, D or arrow keys | Move the paddle in human mode |
| R in human mode | Restart the game preview |
| D | Toggle game rendering |
| + | Cycle evaluation speed |
| S / L | Save / load the local checkpoint |
| Esc | Exit |

Buttons also provide generation restart, agent selection, and the other main controls. Hover over a node or connection for its value. The preview continues playing while evolution is paused. Evaluation always uses fixed simulation steps, regardless of display speed.

## Experiments

Run without a window, choosing the seed and number of objects per episode

```sh
python main.py --headless 15 --seed 42 --objects 8
python -m experiments.plot_history checkpoints/logs/generations.jsonl --output fitness.png
python -m unittest discover -s tests -v
```

Logs append to `checkpoints/logs/generations.jsonl`. Each row contains actual generation statistics and individual fitness values. Start a fresh log by moving the existing file before a new experiment. The plot command reads all rows, including previous runs if they share the file. Compare seeds and episode lengths before drawing conclusions about learning.

## How it works

A neural network converts numerical observations into outputs. Here the inputs are the falling object's X and Y coordinates and the paddle center, normalized to the screen dimensions. The two output activations represent left and right. Their difference controls paddle velocity. The network supplies the decision at every step.

Each connection multiplies its source activation by a weight. A neuron combines incoming signals using a sum, applies its response and bias, and passes the result through an activation function. Feedforward propagation evaluates dependencies in order. This configuration uses tanh activations. The trace follows the node evaluations produced by neat-python and retains intermediate values. Disconnected outputs retain the library's initial value of zero.

NEAT stands for NeuroEvolution of Augmenting Topologies. A genetic algorithm evaluates a population, selects parents and produces offspring. NEAT evolves both connection weights and network structure. Mutations can change weights, enable or disable connections, and add or remove nodes and connections. Crossover combines inherited genes from parents. NEAT uses gene history to align matching genes during crossover.

Speciation groups genetically similar networks. Species compete while allowing structural changes time to develop. The viewer's species panel shows the actual neat-python species membership and mean fitness for the latest evaluated generation. A single species can occur, especially early in a run.

All 50 agents face the same seeded sequence of object positions. An episode ends after the configured number of catches and misses combined. The game uses a fixed 1/60-second step. Fitness rewards catches, penalizes misses and movement distance, adds a bounded catch-rate bonus and a small positioning reward at each encounter. A small inactivity penalty applies when the object is low and outside paddle reach while the paddle remains still. The coefficients live in `ai/fitness.py`. There is no survival bonus or manually programmed tracking strategy.

After evaluation, neat-python performs selection, crossover, mutation and speciation. The next generation repeats the process. Fitness can fluctuate or plateau. Improvement is not guaranteed, and performance on one fixed scenario can overfit that scenario. Change the seed and episode length to explore this effect.

The included `experiments/sample-seed42.jsonl` records a run with seed 42 and eight objects per episode. Best fitness rose from 7.72 in generation 0 to 36.06 in generation 14. It had 14 species at generation 14. This is one run on the training scenario and does not establish generalization.

## Reading the viewer

Green connections have positive weights, red connections have negative weights, and grey connections are disabled. The line width increases with absolute weight magnitude. A positive weight is not inherently better than a negative one. Arrowheads indicate direction. Brighter nodes have greater absolute activation. The displayed numbers retain the sign. Moving markers indicate weighted source signals along enabled edges, with marker size based on the magnitude of the contribution. Feedforward calculations occur in one simulation step, so the animation illustrates direction and magnitude rather than elapsed neural processing time. Disconnected nodes without a traced value remain dim.

The viewer uses NetworkX to arrange nodes from the actual genome. It shows disabled genes when their endpoints are visible. Weight labels can overlap in dense networks; hover to inspect individual edges. The fitness graph uses unsmoothed best and average values from completed generations.

## Architecture and persistence

- `game/` owns physics, collision detection and counters. It has no evolutionary logic.
- `ai/agent.py` maps observations and outputs to movement. `ai/network_trace.py` traces the library's feedforward computations.
- `ai/evolution.py` evaluates the population and delegates reproduction to neat-python. `ai/fitness.py` holds configurable fitness coefficients.
- `config-feedforward` sets the population size, topology mutation rates, species compatibility threshold, elitism and stagnation settings. The default runs continuously. To stop at the configured fitness threshold, set `no_fitness_termination = False`.
- `visualization/` renders the game, network and history. `experiments/` handles statistics, logs and plot export.
- `checkpoints/local/population.pkl` stores the population, history, recorded genomes and random state. `best.pkl` exports the best genome. Save and load through the UI. Loading restarts any partially evaluated generation. Recorded genomes use memory as the run grows.

Only load checkpoints created locally by this application. Pickle can execute code during loading. The UI uses a fixed application-owned checkpoint location and has no arbitrary file import.

## Validation

The unit tests cover game boundaries, spawning, collision and reset, fitness, traced network outputs including disconnected outputs, population evolution, repeatability and checkpoint restoration. The GUI can also be smoke-tested with SDL's dummy video driver in environments without a display.
