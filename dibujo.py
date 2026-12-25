import math

import pygame


def atenuar(color, k):
    return (int(color[0] * k), int(color[1] * k), int(color[2] * k))


def rotar(puntos, angulo):
    c, s = math.cos(angulo), math.sin(angulo)
    return [(px * c - py * s, px * s + py * c) for px, py in puntos]


def poligono(superficie, relleno, borde, puntos, cx, cy, angulo=0.0, grosor=2):
    pts = [(cx + px, cy + py) for px, py in rotar(puntos, angulo)]
    if relleno is not None:
        pygame.draw.polygon(superficie, relleno, pts)
    pygame.draw.polygon(superficie, borde, pts, grosor)
