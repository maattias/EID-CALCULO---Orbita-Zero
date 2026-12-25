import math
import random

import pygame

from graficos.dibujo import atenuar


class Chispa:
    def __init__(self, x, y, color, rapidez=240.0, vida=0.4):
        angulo = random.uniform(0, 2 * math.pi)
        velocidad = random.uniform(0.3, 1.0) * rapidez
        self.x, self.y = x, y
        self.vx = math.cos(angulo) * velocidad
        self.vy = math.sin(angulo) * velocidad
        self.vida = self.vida_max = vida * random.uniform(0.6, 1.0)
        self.color = color

    def actualizar(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt
        return self.vida > 0

    def dibujar(self, sup):
        k = self.vida / self.vida_max
        fin = (self.x - self.vx * 0.04, self.y - self.vy * 0.04)
        pygame.draw.line(sup, atenuar(self.color, 0.3 + 0.7 * k), (self.x, self.y), fin, 2)


class Anillo:
    def __init__(self, x, y, radio_ini, radio_fin, color, vida=0.35, grosor=2):
        self.x, self.y = x, y
        self.r0, self.r1 = radio_ini, radio_fin
        self.vida = self.vida_max = vida
        self.color, self.grosor = color, grosor

    def actualizar(self, dt):
        self.vida -= dt
        return self.vida > 0

    def dibujar(self, sup):
        avance = 1.0 - self.vida / self.vida_max
        radio = self.r0 + (self.r1 - self.r0) * avance
        color = atenuar(self.color, 1.0 - 0.8 * avance)
        pygame.draw.circle(sup, color, (int(self.x), int(self.y)), int(radio), self.grosor)
