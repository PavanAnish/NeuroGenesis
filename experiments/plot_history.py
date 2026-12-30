"""Export unsmoothed fitness history from the lab's JSONL log."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('log', type=Path)
    parser.add_argument('--output', default='fitness.png')
    args = parser.parse_args()
    rows = [json.loads(line)['stats'] for line in args.log.read_text().splitlines() if line.strip()]
    if not rows:
        parser.error('Log is empty')
    fig, ax = plt.subplots()
    for name in ('best', 'average'):
        ax.plot([r['generation'] for r in rows], [r[name] for r in rows], label=name)
    ax.set(xlabel='Generation', ylabel='Fitness', title='NEAT fitness history')
    ax.legend()
    fig.savefig(args.output, dpi=150, bbox_inches='tight')


if __name__ == '__main__':
    main()
