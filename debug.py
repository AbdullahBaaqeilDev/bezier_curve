import pygame
from typing import Any
from settings import BACKGROUND_COLOR


def debug(info: Any = None, x: int = 0, y: int = 0) -> None:

    font = pygame.font.Font(None, 20)
    surf = font.render(info.__str__(), True, "white", BACKGROUND_COLOR)
    rect = surf.get_rect(topleft = (x, y))

    screen = pygame.display.get_surface()
    screen.blit(surf, rect)