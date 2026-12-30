import pygame

BACKGROUND = (13, 17, 27)
PANEL = (21, 28, 42)
BORDER = (43, 55, 75)
TEXT = (229, 231, 235)
MUTED = (148, 163, 184)
ACCENT = (96, 165, 250)


def label(surface, font, text, x, y, color=TEXT):
    surface.blit(font.render(text, True, color), (x, y))


def panel(surface, rect):
    pygame.draw.rect(surface, PANEL, rect, border_radius=10)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=10)


def stat_chip(surface, font, caption, value, x, y):
    caption_image = font.render(caption, True, MUTED)
    value_image = font.render(str(value), True, TEXT)
    rect = pygame.Rect(x, y, caption_image.get_width() + value_image.get_width() + 27, 30)
    pygame.draw.rect(surface, PANEL, rect, border_radius=7)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=7)
    surface.blit(caption_image, (x+9, y+5))
    surface.blit(value_image, (x+17+caption_image.get_width(), y+5))
    return rect.right + 8


def button(surface, font, rect, text, primary=False, active=False):
    hover = rect.collidepoint(pygame.mouse.get_pos())
    if primary:
        fill = (59, 130, 246) if hover else (37, 99, 205)
        border = ACCENT
    elif active:
        fill = (36, 62, 91) if hover else (29, 49, 75)
        border = (67, 111, 165)
    else:
        fill = (48, 63, 85) if hover else (30, 40, 57)
        border = BORDER
    pygame.draw.rect(surface, fill, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 1, border_radius=6)
    image = font.render(text, True, TEXT)
    surface.blit(image, image.get_rect(center=rect.center))
