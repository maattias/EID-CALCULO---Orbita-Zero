import math
import random

import pygame

from ajustes import ANCHO, ALTO, CAMPO_ARRIBA, CAMPO_ABAJO, COLOR_FONDO
from graficos.dibujo import atenuar


class Fondo:
    def __init__(self):
        self.estrellas = []
        for capa, (cantidad, velocidad, brillo) in enumerate([(70, 14, 0.35), (45, 32, 0.6), (22, 70, 0.95)]):
            for _ in range(cantidad):
                self.estrellas.append([random.uniform(0, ANCHO), random.uniform(0, ALTO),
                                       velocidad, 1 + capa // 2, brillo])
        self.tiempo = 0.0
        self.base = pygame.Surface((ANCHO, ALTO))
        self.base.fill(COLOR_FONDO)
        centro = (ANCHO // 2, (CAMPO_ARRIBA + CAMPO_ABAJO) // 2)
        for radio in (110, 210, 310, 410, 510):
            pygame.draw.circle(self.base, (12, 26, 34), centro, radio, 1)
        for grado in range(0, 360, 30):
            a = math.radians(grado)
            pygame.draw.line(self.base, (12, 26, 34), centro,
                             (centro[0] + math.cos(a) * 520, centro[1] + math.sin(a) * 520), 1)
        self.centro = centro

    def actualizar(self, dt):
        self.tiempo += dt
        for estrella in self.estrellas:
            estrella[1] += estrella[2] * dt
            if estrella[1] > ALTO:
                estrella[1] = 0
                estrella[0] = random.uniform(0, ANCHO)

    def dibujar(self, sup):
        sup.blit(self.base, (0, 0))
        barrido = self.tiempo * 0.7
        for paso in range(10):
            a = barrido - paso * 0.045
            color = atenuar((30, 90, 70), 1.0 - paso / 10)
            pygame.draw.line(sup, color, self.centro,
                             (self.centro[0] + math.cos(a) * 520, self.centro[1] + math.sin(a) * 520), 1)
        for x, y, _, tam, brillo in self.estrellas:
            v = int(200 * brillo)
            pygame.draw.rect(sup, (v, v, min(255, v + 30)), (int(x), int(y), tam, tam))
