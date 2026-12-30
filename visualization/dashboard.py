import pygame


def label(surface, font, text, x, y, color=(229, 231, 235)):
    surface.blit(font.render(text, True, color), (x, y))


def panel(surface, rect):
    pygame.draw.rect(surface, (21, 28, 42), rect, border_radius=10)
