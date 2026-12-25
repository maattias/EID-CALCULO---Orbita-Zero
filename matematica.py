import math

from ajustes import (BASICA_VELOCIDAD, PARABOLA_DISTANCIA, PARABOLA_ALTURA, PARABOLA_P, PARABOLA_VX,
                     ELIPSE_A, ELIPSE_B, ELIPSE_OMEGA)


def sinusoide(a, b, c, d, x):
    return a * math.sin(b * x + c) + d


def posicion_basica(x0, y0, t):
    return x0, y0 - BASICA_VELOCIDAD * t


def vertice_parabola(x0, y0, orientacion):
    return x0 + orientacion * PARABOLA_DISTANCIA, y0 - PARABOLA_ALTURA


def posicion_parabolica(x0, y0, orientacion, t):
    h, k = vertice_parabola(x0, y0, orientacion)
    x = x0 + orientacion * PARABOLA_VX * t
    y = k + (x - h) ** 2 / (4 * PARABOLA_P)
    return x, y


def centro_elipse(x0, y0):
    return x0, y0 - ELIPSE_B


def posicion_eliptica(x0, y0, orientacion, t):
    h, k = centro_elipse(x0, y0)
    angulo = math.pi / 2 - orientacion * ELIPSE_OMEGA * t
    return h + ELIPSE_A * math.cos(angulo), k + ELIPSE_B * math.sin(angulo)


def distancia_cuadrada(x1, y1, x2, y2):
    return (x1 - x2) ** 2 + (y1 - y2) ** 2


def hay_colision(x1, y1, r1, x2, y2, r2):
    return distancia_cuadrada(x1, y1, x2, y2) <= (r1 + r2) ** 2


def limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))
