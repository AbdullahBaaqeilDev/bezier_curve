import pygame
import pygame.gfxdraw as draw
from pygame.math import Vector2, lerp
from settings import *


def drawPoint(surface: pygame.Surface, p: Vector2, radius: int = POINT_RADIUS_1, color: tuple[int, int, int] = ENDPOINTS_COLOR, filled: bool = True) -> None:

    if filled:
        
        draw.filled_circle(surface, int(p.x), int(p.y), radius, color)
        draw.aacircle(surface, int(p.x), int(p.y), radius, color)
    else:

        draw.aacircle(surface, int(p.x), int(p.y), radius, color)

def drawCurveFromPoints(surface: pygame.Surface, points: list[Vector2]) -> None:

    pygame.draw.aalines(
        surface,
        CURVE_COLOR,
        False,
        points,
    )

def lerp(a: float|Vector2, b: float|Vector2, t: float) -> float|Vector2:
    return (1 - t) * a + t * b

def linearBezierFormula(p0: Vector2, p1: Vector2, t: float) -> Vector2:

    return (1 - t) * p0 + t * p1

def quadraticBezierFormula(p0: Vector2, p1: Vector2, p2: Vector2, t: float) -> Vector2:

    return (1 - t) * ((1 - t) * p0 + t * p1) + t * ((1 - t) * p1 + t * p2)