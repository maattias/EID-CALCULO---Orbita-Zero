import math

import pygame

from ajustes import (ANCHO, CAMPO_ARRIBA, CAMPO_ABAJO, CAMPO_IZQUIERDA, CAMPO_DERECHA, PANEL,
                     VERDE, AMBAR, CIAN, VIDA_NAVE, VELOCIDAD_NAVE, RECARGA_ARMA)
from matematica import limitar
from graficos.dibujo import poligono
from entidades.proyectiles import Proyectil


class Nave:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.x = ANCHO / 2
        self.y = CAMPO_ABAJO - 50.0
        self.vida = VIDA_NAVE
        self.invulnerable = 0.0
        self.orientacion = 1
        self.arma = "basica"
        self.recarga = {"parabolica": 0.0, "elipse": 0.0}
        self.canon = 1

    def mover(self, teclas, dt):
        dx = int(teclas[pygame.K_RIGHT]) - int(teclas[pygame.K_LEFT])
        dy = int(teclas[pygame.K_DOWN]) - int(teclas[pygame.K_UP])
        velocidad = VELOCIDAD_NAVE
        if dx != 0 and dy != 0:
            velocidad /= math.sqrt(2)
        self.x = limitar(self.x + dx * velocidad * dt, CAMPO_IZQUIERDA + 22, CAMPO_DERECHA - 22)
        self.y = limitar(self.y + dy * velocidad * dt, CAMPO_ARRIBA + 26, CAMPO_ABAJO - 18)
        if dx != 0:
            self.orientacion = dx

    def actualizar_tiempos(self, dt):
        self.invulnerable = max(0.0, self.invulnerable - dt)
        for clave in self.recarga:
            self.recarga[clave] = max(0.0, self.recarga[clave] - dt)

    def disparar(self):
        if self.arma == "basica":
            self.canon = -self.canon
            return [Proyectil("basica", self.x + 9 * self.canon, self.y - 20, self.orientacion)]
        if self.recarga[self.arma] > 0:
            return []
        self.recarga[self.arma] = RECARGA_ARMA[self.arma]
        return [Proyectil(self.arma, self.x, self.y - 20, self.orientacion)]

    def dibujar(self, sup, tiempo):
        if self.invulnerable > 0:
            pygame.draw.circle(sup, CIAN, (int(self.x), int(self.y)), 26, 1)
            if int(tiempo * 14) % 2 == 0:
                return
        llama = 8 + 5 * math.sin(tiempo * 40)
        poligono(sup, None, AMBAR, [(-5, 12), (0, 12 + llama), (5, 12)], self.x, self.y)
        cuerpo = [(0, -24), (8, -4), (21, 16), (8, 10), (0, 14), (-8, 10), (-21, 16), (-8, -4)]
        poligono(sup, PANEL, VERDE, cuerpo, self.x, self.y)
        poligono(sup, VERDE, VERDE, [(0, -12), (4, 0), (-4, 0)], self.x, self.y, grosor=1)
