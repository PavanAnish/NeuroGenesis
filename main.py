import argparse
from pathlib import Path
import random
import pygame
from ai.agent import Agent
from ai.evolution import Evolution, ROOT
from game.environment import Environment
from visualization import neural_viewer, fitness_graph, renderer, dashboard
from experiments.generation_logger import GenerationLogger

CHECKPOINT = ROOT / 'checkpoints' / 'local'


def run_ui(seed, objects):
    pygame.init()
    screen = pygame.display.set_mode((1320, 860))
    pygame.display.set_caption('NEAT Evolution Lab')
    font = pygame.font.Font(None, 23)
    small = pygame.font.Font(None, 18)
    title = pygame.font.Font(None, 34)
    clock = pygame.time.Clock()
    evo = Evolution(seed, objects)
    logger = GenerationLogger(ROOT / 'checkpoints' / 'logs')
    running = False
    human = False
    show_game = True
    activations = weights = True
    speed = 1
    species_view = False
    species_offset = 0
    ui_rng = random.Random(seed)
    selected = 0
    generation = -1
    jobs = []
    cursor = 0
    preview_env = Environment(seed)
    agent = None
    genome = None
    buttons = []

    def choices():
        if generation >= 0 and generation < len(evo.archive):
            return evo.archive[generation]
        return [g for _, g in sorted(evo.population.population.items())]

    def select(index, reset_preview=False):
        nonlocal selected, agent, genome, preview_env
        pool = choices()
        selected = index % len(pool)
        genome = pool[selected]
        agent = Agent(genome, evo.config)
        if reset_preview:
            preview_env = Environment(seed)

    def reset_jobs():
        nonlocal jobs, cursor
        jobs = evo.start_generation()
        cursor = 0

    def command(cmd):
        nonlocal running, human, show_game, activations, weights, speed, generation, species_view
        nonlocal evo, jobs, cursor
        if cmd == 'run':
            if human:
                show_game = True
            running = not running if not evo.finished else False
            human = False
        elif cmd == 'reset':
            evo = Evolution(seed, objects)
            generation = -1
            running = False
            human = False
            reset_jobs()
            select(0, reset_preview=True)
        elif cmd == 'restart':
            running = False
            reset_jobs()
        elif cmd == 'speed':
            speed = {1: 5, 5: 20, 20: 50, 50: 1}[speed]
        elif cmd == 'next':
            select(selected+1)
        elif cmd == 'prev':
            select(selected-1)
        elif cmd == 'best':
            if evo.archive:
                generation = max(range(len(evo.archive)), key=lambda i: evo.history[i].best)
                select(0)
        elif cmd == 'random':
            select(ui_rng.randrange(len(choices())))
        elif cmd == 'older':
            if evo.archive:
                generation = max(0, (len(evo.archive)-1 if generation < 0 else generation)-1)
                select(0)
        elif cmd == 'newer':
            generation = min(len(evo.archive)-1, generation+1) if evo.archive else -1
            select(0)
        elif cmd == 'species':
            species_view = not species_view
        elif cmd == 'weights':
            weights = not weights
        elif cmd == 'signals':
            activations = not activations
        elif cmd == 'render':
            show_game = not show_game
        elif cmd == 'human':
            human = not human
            show_game = True
            running = False
        elif cmd == 'save':
            evo.save(CHECKPOINT)
        elif cmd == 'load':
            try:
                evo = Evolution.load(CHECKPOINT)
                running = False
                generation = len(evo.archive)-1
                reset_jobs()
                select(0, reset_preview=True)
            except ValueError as exc:
                print(exc)

    reset_jobs()
    select(0)
    alive = True
    key_commands = {pygame.K_SPACE: 'run', pygame.K_r: 'reset', pygame.K_g: 'older',
                    pygame.K_h: 'newer', pygame.K_b: 'best', pygame.K_n: 'random',
                    pygame.K_LEFTBRACKET: 'prev', pygame.K_RIGHTBRACKET: 'next',
                    pygame.K_w: 'weights', pygame.K_v: 'signals', pygame.K_d: 'render',
                    pygame.K_t: 'species', pygame.K_m: 'human', pygame.K_s: 'save', pygame.K_l: 'load',
                    pygame.K_PLUS: 'speed', pygame.K_EQUALS: 'speed'}
    while alive:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                alive = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    alive = False
                elif human and event.key in (pygame.K_a, pygame.K_d, pygame.K_LEFT, pygame.K_RIGHT):
                    pass
                elif human and event.key == pygame.K_r:
                    preview_env.reset()
                elif event.key in key_commands:
                    command(key_commands[event.key])
            elif event.type == pygame.MOUSEWHEEL and species_view:
                limit = max(0, len(evo.history[-1].species) - 17) if evo.history else 0
                species_offset = max(0, min(limit, species_offset - event.y))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for rect, cmd in buttons:
                    if rect.collidepoint(event.pos):
                        command(cmd)
                        break
        if running:
            for _ in range(speed):
                if cursor < len(jobs):
                    key, g = jobs[cursor]
                    evo.evaluate_one(key, g)
                    cursor += 1
                if cursor == len(jobs):
                    stats = evo.finish_generation()
                    if evo.finished:
                        running = False
                    logger.log(stats, {g.key: g.fitness for g in evo.last_genomes})
                    generation = len(evo.archive)-1
                    select(0)
                    reset_jobs()
        if human:
            keys = pygame.key.get_pressed()
            direction = int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        else:
            direction = agent.action(preview_env)
        preview_env.step(direction)
        screen.fill(dashboard.BACKGROUND)
        L = lambda text, x, y, color=dashboard.TEXT: dashboard.label(screen, font, text, x, y, color)
        pygame.draw.rect(screen, dashboard.ACCENT, (20, 18, 5, 25), border_radius=3)
        dashboard.label(screen, title, 'NEAT Evolution Lab', 34, 12)
        latest = evo.history[-1] if evo.history else None
        status = 'Human' if human else ('Running' if running else 'Paused')
        status_color = (22, 199, 132) if running else dashboard.MUTED
        pygame.draw.circle(screen, status_color, (1240, 29), 5)
        dashboard.label(screen, small, status, 1250, 21, status_color)
        x = 20
        for caption, value in [('Generation', evo.population.generation), ('Population', 50),
                               ('Species', len(evo.population.species.species)),
                               ('Best', f'{latest.best if latest else 0:.2f}'),
                               ('Average', f'{latest.average if latest else 0:.2f}'),
                               ('Best ever', f'{evo.best_ever if latest else 0:.2f}')]:
            x = dashboard.stat_chip(screen, small, caption, value, x, 54)
        left = pygame.Rect(20, 94, 630, 520)
        right = pygame.Rect(665, 94, 635, 520)
        dashboard.panel(screen, left)
        dashboard.panel(screen, right)
        L('Game  /  ' + ('Keyboard' if human else 'Agent preview'), 34, 105, dashboard.ACCENT)
        game_rect = pygame.Rect(34, 136, 602, 451)
        if show_game:
            renderer.draw_game(screen, preview_env, game_rect)
        L(f'Catches {preview_env.catches}   Misses {preview_env.misses}   Score {preview_env.score}'
          f'   Rate {preview_env.catch_rate:.0%}   Time {preview_env.steps/60:.1f}s', 34, 590)
        L(f'Network  /  Agent {selected+1}  ·  ' + (f'Gen {generation}' if generation >= 0 else 'Initial population'), 680, 105, dashboard.ACCENT)
        if species_view:
            L('Species  /  Latest evaluated generation', 680, 145)
            if latest:
                species_offset = min(species_offset, max(0, len(latest.species)-17))
                for i, (sid, data) in enumerate(sorted(latest.species.items())[species_offset:species_offset+17]):
                    dashboard.label(screen, small, f'Species {sid}   ·   {data["size"]} agents   ·   mean fitness {data["fitness"]:.2f}',
                                    685, 177+i*23)
        else:
            network_rect = pygame.Rect(680, 145, 602, 410)
            neural_viewer.draw(screen, genome, evo.config, agent.trace.values,
                               network_rect, small, weights, activations, pygame.time.get_ticks()/900)
            detail = neural_viewer.inspect(genome, evo.config, agent.trace.values, network_rect, pygame.mouse.get_pos())
            dashboard.label(screen, small, detail, 680, 560)
            L('Green +   Red −   Grey disabled', 680, 583)
        graph = pygame.Rect(20, 627, 760, 150)
        fitness_graph.draw(screen, evo.history, graph, small)
        dashboard.panel(screen, pygame.Rect(795, 627, 505, 150))
        L(f'Evaluation  {cursor}/{len(jobs)}', 810, 636)
        dashboard.label(screen, small, f'Speed {speed}x', 1200, 640, dashboard.MUTED)
        track = pygame.Rect(810, 666, 470, 8)
        pygame.draw.rect(screen, dashboard.BORDER, track, border_radius=4)
        if jobs and cursor:
            pygame.draw.rect(screen, dashboard.ACCENT, (track.x, track.y, int(track.width*cursor/len(jobs)), track.height),
                             border_radius=4)
        if latest:
            rate = latest.catches / latest.objects if latest.objects else 0
            L(f'Last generation  ·  Catch rate {rate:.0%}', 810, 688)
            sizes = ', '.join(f'{k}:{v["size"]}' for k, v in list(latest.species.items())[:5])
            dashboard.label(screen, small, 'Species sizes  ' + sizes, 810, 718, dashboard.MUTED)
        else:
            dashboard.label(screen, small, 'Start evolution to evaluate the population.', 810, 692, dashboard.MUTED)
        buttons = []
        items = [('Pause' if running else 'Start', 'run'), ('Reset', 'reset'), ('Speed', 'speed'),
                 ('Prev', 'prev'), ('Next', 'next'), ('Best', 'best'), ('Random', 'random'),
                 ('Older', 'older'), ('Newer', 'newer'), ('Signals', 'signals'),
                 ('Weights', 'weights'), ('Species', 'species'), ('Game', 'render'), ('Agent' if human else 'Human', 'human'),
                 ('Save', 'save'), ('Load', 'load'), ('Restart gen', 'restart')]
        x = 20
        for label, cmd in items:
            width = max(42, font.size(label)[0]+16)
            rect = pygame.Rect(x, 790, width, 32)
            active = ((cmd == 'human' and human) or (cmd == 'species' and species_view)
                      or (cmd == 'render' and show_game) or (cmd == 'signals' and activations)
                      or (cmd == 'weights' and weights))
            dashboard.button(screen, font, rect, label, primary=cmd == 'run', active=active)
            buttons.append((rect, cmd))
            x += width+5
        dashboard.label(screen, small, 'Space run/pause   R reset   [ ] agent   B best   N random   G/H generation   '
                        'W weights   V signals   T species   M human   S/L save/load   D game   + speed   Esc exit', 20, 832)
        pygame.display.flip()
    pygame.quit()


def main():
    parser = argparse.ArgumentParser(description='Local NEAT Evolution Lab')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--objects', type=int, default=8)
    parser.add_argument('--headless', type=int, metavar='GENERATIONS')
    args = parser.parse_args()
    if args.objects < 1:
        parser.error('--objects must be positive')
    if args.headless is not None:
        evo = Evolution(args.seed, args.objects)
        for _ in range(args.headless):
            s = evo.run_generation()
            print(f'Generation {s.generation}: best={s.best:.3f} average={s.average:.3f} species={len(s.species)}')
            GenerationLogger(ROOT / 'checkpoints' / 'logs').log(s, {g.key: g.fitness for g in evo.last_genomes})
            if evo.finished:
                break
        return
    run_ui(args.seed, args.objects)


if __name__ == '__main__':
    main()
