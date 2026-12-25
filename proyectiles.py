import pygame

from ajustes import (CAMPO_ARRIBA, CAMPO_ABAJO, CAMPO_IZQUIERDA, CAMPO_DERECHA, BLANCO,
                     BASICA_RADIO, PARABOLA_RADIO, ELIPSE_DURACION, ELIPSE_RADIO, COLOR_ARMA,
                     DANO_ARMA)
from matematica import posicion_basica, posicion_parabolica, posicion_eliptica
from graficos.dibujo import atenuar


class Proyectil:
    def __init__(self, tipo, x0, y0, orientacion):
        self.tipo = tipo
        self.x0, self.y0 = x0, y0
        self.orientacion = orientacion
        self.t = 0.0
        self.x, self.y = x0, y0
        self.vivo = True
        self.impactados = set()
        self.estela = []
        self.dano = DANO_ARMA[tipo]
        if tipo == "basica":
            self.radio, self.largo_estela = BASICA_RADIO, 0
        elif tipo == "parabolica":
            self.radio, self.largo_estela = PARABOLA_RADIO, 12
        else:
            self.radio, self.largo_estela = ELIPSE_RADIO, 16

    def posicion(self, t):
        if self.tipo == "basica":
            return posicion_basica(self.x0, self.y0, t)
        if self.tipo == "parabolica":
            return posicion_parabolica(self.x0, self.y0, self.orientacion, t)
        return posicion_eliptica(self.x0, self.y0, self.orientacion, t)

    def actualizar(self, dt):
        self.t += dt
        self.x, self.y = self.posicion(self.t)
        if self.largo_estela:
            self.estela.append((self.x, self.y))
            if len(self.estela) > self.largo_estela:
                self.estela.pop(0)
        if self.tipo == "basica" and self.y < CAMPO_ARRIBA - 20:
            self.vivo = False
        elif self.tipo == "parabolica":
            if self.y > CAMPO_ABAJO + 20 or self.x < CAMPO_IZQUIERDA - 20 or self.x > CAMPO_DERECHA + 20:
                self.vivo = False
        elif self.tipo == "elipse" and self.t >= ELIPSE_DURACION:
            self.vivo = False

    def dibujar(self, sup):
        color = COLOR_ARMA[self.tipo]
        if self.tipo == "basica":
            pygame.draw.line(sup, color, (self.x, self.y), (self.x, self.y + 16), 3)
            return
        for i, (ex, ey) in enumerate(self.estela):
            k = (i + 1) / len(self.estela)
            pygame.draw.circle(sup, atenuar(color, 0.15 + 0.5 * k), (int(ex), int(ey)), max(1, int(self.radio * k * 0.7)))
        pygame.draw.circle(sup, color, (int(self.x), int(self.y)), self.radio)
        pygame.draw.circle(sup, BLANCO, (int(self.x), int(self.y)), max(2, self.radio // 2))


class BalaEnemiga:
    def __init__(self, x, y, vx, vy, dano, color):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.dano, self.color = dano, color
        self.radio = 5
        self.vivo = True

    def actualizar(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        if (self.x < CAMPO_IZQUIERDA or self.x > CAMPO_DERECHA or
                self.y < CAMPO_ARRIBA or self.y > CAMPO_ABAJO):
            self.vivo = False

    def dibujar(self, sup):
        pygame.draw.circle(sup, self.color, (int(self.x), int(self.y)), self.radio, 2)
        pygame.draw.circle(sup, BLANCO, (int(self.x), int(self.y)), 1)
