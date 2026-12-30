import pygame


def draw_game(surface, env, rect):
    panel = pygame.Surface((800, 600))
    panel.fill((13, 17, 27))
    pygame.draw.rect(panel, (96, 165, 250),
                     (round(env.paddle.x), env.paddle.y, env.paddle.width, env.paddle.height),
                     border_radius=5)
    pygame.draw.circle(panel, (250, 204, 85), (round(env.ball.x), round(env.ball.y)), env.ball.radius)
    surface.blit(pygame.transform.smoothscale(panel, rect.size), rect)
