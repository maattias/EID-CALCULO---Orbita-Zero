import math
import random

import pygame

from ajustes import CAMPO_IZQUIERDA, CAMPO_DERECHA, PANEL, GRIS, BLANCO, AMBAR, ROSA, CORAL, TIPOS
from matematica import sinusoide, hay_colision, limitar
from graficos.dibujo import poligono
from entidades.proyectiles import BalaEnemiga


class Enemigo:
    contador = 0

    def __init__(self, tipo, lado):
        Enemigo.contador += 1
        self.ident = Enemigo.contador
        self.tipo = tipo
        self.datos = TIPOS[tipo]
        self.radio = self.datos["radio"]
        self.vida = self.vida_max = self.datos["vida"]
        self.direccion = 1 if lado == "izq" else -1
        self.x = CAMPO_IZQUIERDA - self.radio if lado == "izq" else CAMPO_DERECHA + self.radio
        self.y = self.calcular_y(self.x)
        self.x_anterior = self.x
        self.dentro = False
        self.muerto = False
        self.t = 0.0
        self.destello = 0.0
        self.recarga = random.uniform(1.0, self.datos["intervalo"])

    def calcular_y(self, x):
        d = self.datos
        return sinusoide(d["A"], d["B"], d["C"], d["D"], x)

    @property
    def fase_dos(self):
        return self.tipo == 4 and self.vida <= self.vida_max / 2

    @property
    def velocidad_x(self):
        rapidez = self.datos["velocidad"] * (1.4 if self.fase_dos else 1.0)
        return self.direccion * rapidez

    @property
    def visible(self):
        return self.x + self.radio > CAMPO_IZQUIERDA and self.x - self.radio < CAMPO_DERECHA

    def mover(self, dt):
        self.t += dt
        self.destello = max(0.0, self.destello - dt)
        self.x_anterior = self.x
        self.x += self.velocidad_x * dt
        minimo = CAMPO_IZQUIERDA + self.radio
        maximo = CAMPO_DERECHA - self.radio
        if self.dentro:
            if self.x < minimo:
                self.x = minimo
                self.direccion = 1
            elif self.x > maximo:
                self.x = maximo
                self.direccion = -1
        elif minimo <= self.x <= maximo:
            self.dentro = True
        self.y = self.calcular_y(self.x)

    def deshacer_paso(self):
        self.x = self.x_anterior
        self.empujar(0)

    def empujar(self, desplazamiento):
        self.x = limitar(self.x + desplazamiento, CAMPO_IZQUIERDA + self.radio, CAMPO_DERECHA - self.radio)
        self.y = self.calcular_y(self.x)

    def recibir_dano(self, cantidad):
        self.vida -= cantidad
        self.destello = 0.08
        if self.vida <= 0:
            self.vida = 0
            self.muerto = True

    def disparar(self, nave, dt):
        if not self.dentro:
            return []
        self.recarga -= dt
        if self.recarga > 0:
            return []
        d = self.datos
        self.recarga = d["intervalo"] * (0.6 if self.fase_dos else 1.0) * random.uniform(0.8, 1.2)
        if d["apunta"]:
            base = math.atan2(nave.y - self.y, nave.x - self.x)
        else:
            base = math.pi / 2
        desvios = [-0.3, 0.0, 0.3] if self.fase_dos else [0.0]
        balas = []
        for desvio in desvios:
            a = base + desvio
            balas.append(BalaEnemiga(self.x, self.y + self.radio * 0.5,
                                     math.cos(a) * d["vel_bala"], math.sin(a) * d["vel_bala"],
                                     d["dano_bala"], d["color"]))
        return balas

    def dibujar(self, sup):
        color = BLANCO if self.destello > 0 else self.datos["color"]
        dibujos = {1: self.dibujar_dron, 2: self.dibujar_centinela,
                   3: self.dibujar_acechador, 4: self.dibujar_jefe}
        dibujos[self.tipo](sup, color)
        if self.tipo != 4 and self.vida < self.vida_max:
            ancho = self.radio * 2
            pygame.draw.rect(sup, GRIS, (self.x - self.radio, self.y - self.radio - 12, ancho, 4), 1)
            relleno = ancho * self.vida / self.vida_max
            pygame.draw.rect(sup, color, (self.x - self.radio, self.y - self.radio - 12, relleno, 4))

    def dibujar_dron(self, sup, color):
        r, x, y, t = self.radio, self.x, self.y, self.t
        aleteo = 6 * math.sin(t * 9)
        poligono(sup, PANEL, color, [(r * 0.7, -4), (r * 1.35, -10 + aleteo), (r * 1.35, 10 - aleteo), (r * 0.7, 4)], x, y)
        poligono(sup, PANEL, color, [(-r * 0.7, -4), (-r * 1.35, -10 + aleteo), (-r * 1.35, 10 - aleteo), (-r * 0.7, 4)], x, y)
        poligono(sup, PANEL, color, [(0, -r), (r * 0.7, 0), (0, r * 0.9), (-r * 0.7, 0)], x, y)
        pygame.draw.circle(sup, AMBAR, (int(x), int(y)), 4 + int(2 * (1 + math.sin(t * 6)) / 2))

    def dibujar_centinela(self, sup, color):
        r, x, y, t = self.radio, self.x, self.y, self.t
        casco = [(-r * 1.1, 0), (-r * 0.6, -r * 0.55), (r * 0.6, -r * 0.55), (r * 1.1, 0), (r * 0.6, r * 0.55), (-r * 0.6, r * 0.55)]
        poligono(sup, PANEL, color, casco, x, y)
        for lado in (-1, 1):
            pygame.draw.circle(sup, color, (int(x + lado * r * 0.85), int(y)), 7, 2)
        pygame.draw.line(sup, color, (x, y + r * 0.55), (x, y + r * 0.95), 3)
        ojo_x = x + 10 * math.sin(t * 2.5)
        pygame.draw.rect(sup, AMBAR, (ojo_x - 9, y - 3, 18, 6))

    def dibujar_acechador(self, sup, color):
        r, x, y, t = self.radio, self.x, self.y, self.t
        for k in range(3):
            angulo = t * 2.2 + k * 2 * math.pi / 3
            poligono(sup, PANEL, color, [(-9, -r * 0.3), (0, -r * 1.05), (9, -r * 0.3)], x, y, angulo)
        pygame.draw.circle(sup, PANEL, (int(x), int(y)), int(r * 0.38))
        pygame.draw.circle(sup, color, (int(x), int(y)), int(r * 0.38), 2)
        pygame.draw.circle(sup, ROSA, (int(x), int(y)), 4)

    def dibujar_jefe(self, sup, color):
        r, x, y, t = self.radio, self.x, self.y, self.t
        octagono = [(math.cos(math.radians(22.5 + 45 * k)) * r * 0.95, math.sin(math.radians(22.5 + 45 * k)) * r * 0.95) for k in range(8)]
        poligono(sup, PANEL, color, octagono, x, y, grosor=3)
        interior = [(px * 0.6, py * 0.6) for px, py in octagono]
        poligono(sup, None, GRIS, interior, x, y, -t * 0.4, 2)
        for k in range(4):
            angulo = math.radians(45 + 90 * k)
            tx, ty = x + math.cos(angulo) * r * 1.0, y + math.sin(angulo) * r * 1.0
            poligono(sup, PANEL, color, [(-9, -9), (9, -9), (9, 9), (-9, 9)], tx, ty, angulo, 2)
        caja = pygame.Rect(0, 0, r * 2.5, r * 2.5)
        caja.center = (x, y)
        for k in range(2):
            inicio = t * 0.9 + k * math.pi
            pygame.draw.arc(sup, color, caja, inicio, inicio + 1.2, 3)
        brazo = t * 1.3
        punta = (x + math.cos(brazo) * r * 0.85, y + math.sin(brazo) * r * 0.85)
        pygame.draw.line(sup, color, (x, y), punta, 2)
        pygame.draw.circle(sup, color, (int(punta[0]), int(punta[1])), 5)
        nucleo = CORAL if self.fase_dos else AMBAR
        pulso = 14 + int(4 * math.sin(t * (9 if self.fase_dos else 4)))
        pygame.draw.circle(sup, nucleo, (int(x), int(y)), pulso)
        pygame.draw.circle(sup, BLANCO, (int(x), int(y)), pulso, 2)


def choque_entre_enemigos(e1, e2, dt):
    if not (e1.dentro and e2.dentro):
        return
    if not hay_colision(e1.x, e1.y, e1.radio, e2.x, e2.y, e2.radio):
        return
    dx = e2.x - e1.x
    if dx * (e2.velocidad_x - e1.velocidad_x) < 0:
        e1.deshacer_paso()
        e2.deshacer_paso()
        e1.direccion = -e1.direccion
        e2.direccion = -e2.direccion
    else:
        signo = 1 if dx >= 0 else -1
        e1.empujar(-signo * 60 * dt)
        e2.empujar(signo * 60 * dt)
