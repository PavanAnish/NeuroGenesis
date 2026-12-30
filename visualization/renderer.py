import pygame


def draw_game(surface, env, rect):
    panel = pygame.Surface((800, 600))
    panel.fill((13, 17, 27))
    # Subtle court guides leave the moving objects easy to see.
    for x in range(40, 800, 40):
        pygame.draw.line(panel, (20, 27, 39), (x, 0), (x, 600))
    for y in range(40, 600, 40):
        pygame.draw.line(panel, (20, 27, 39), (0, y), (800, y))
    pygame.draw.line(panel, (43, 55, 75), (0, 582), (800, 582), 2)
    pygame.draw.rect(panel, (96, 165, 250),
                     (round(env.paddle.x), env.paddle.y, env.paddle.width, env.paddle.height),
                     border_radius=5)
    pygame.draw.circle(panel, (250, 204, 85), (round(env.ball.x), round(env.ball.y)), env.ball.radius)
    surface.blit(pygame.transform.smoothscale(panel, rect.size), rect)
