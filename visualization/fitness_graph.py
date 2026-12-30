import pygame
from visualization.dashboard import panel, MUTED, TEXT, BORDER


def draw(surface, history, rect, font):
    panel(surface, rect)
    if not history:
        surface.blit(font.render('Fitness history', True, TEXT), (rect.x+16, rect.y+10))
        surface.blit(font.render('Waiting for the first generation', True, MUTED), (rect.x+16, rect.y+35))
        for y in range(rect.y+65, rect.bottom-10, 20):
            pygame.draw.line(surface, BORDER, (rect.x+16, y), (rect.right-16, y))
        return
    vals = [v for h in history for v in (h.best, h.average)]
    low, high = min(vals), max(vals)
    span = max(1, high-low)
    plot = rect.inflate(-40, -54)
    for i in range(1, 4):
        y = plot.top + i*plot.height/4
        pygame.draw.line(surface, BORDER, (plot.left, y), (plot.right, y))
    for attr, color in [('best', (96, 165, 250)), ('average', (22, 199, 132))]:
        points = [(plot.left + i*plot.width/max(1, len(history)-1),
                   plot.bottom-(getattr(h, attr)-low)*plot.height/span)
                  for i, h in enumerate(history)]
        if len(points) > 1:
            pygame.draw.lines(surface, color, False, points, 2)
        elif points:
            pygame.draw.circle(surface, color, points[0], 3)
    surface.blit(font.render(f'Fitness   Best (blue) / Average (green)    {low:.1f} to {high:.1f}', True,
                             (229, 231, 235)), (rect.x+16, rect.y+8))
