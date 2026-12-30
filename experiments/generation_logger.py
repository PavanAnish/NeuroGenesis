import json
from pathlib import Path


class GenerationLogger:
    def __init__(self, directory):
        self.directory = Path(directory)

    def log(self, stats, individuals):
        self.directory.mkdir(parents=True, exist_ok=True)
        with (self.directory / 'generations.jsonl').open('a') as f:
            f.write(json.dumps(dict(stats=stats.as_dict(), individuals=individuals)) + '\n')
