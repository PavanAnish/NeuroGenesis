import pygame


def draw(surface, history, rect, font):
    pygame.draw.rect(surface, (21, 28, 42), rect, border_radius=8)
    if not history:
        surface.blit(font.render('Fitness history appears after the first generation', True,
                                 (148, 163, 184)), (rect.x+16, rect.y+12))
        return
    vals = [v for h in history for v in (h.best, h.average)]
    low, high = min(vals), max(vals)
    span = max(1, high-low)
    plot = rect.inflate(-40, -54)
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
