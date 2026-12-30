import pygame


def caught(ball, paddle):
    r = ball.radius
    return pygame.Rect(round(ball.x-r), round(ball.y-r), 2*r, 2*r).colliderect(
        pygame.Rect(round(paddle.x), paddle.y, paddle.width, paddle.height))
