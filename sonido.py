import math
import random

import pygame


class Sonidos:
    def __init__(self):
        self.activo = False
        self.tasa, self.canales = 22050, 1
        self.silencio = False
        self.sonidos = {}
        self.ultimo = {}
        self.musica = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            self.tasa, formato, self.canales = pygame.mixer.get_init()
            if formato != -16:
                return
            self.activo = True
            self.crear_sonidos()
        except (pygame.error, NotImplementedError):
            self.activo = False

    def tono(self, f_inicial, f_final, duracion, volumen, forma="seno", ruido=0.0):
        muestras = int(self.tasa * duracion)
        datos = bytearray()
        fase = 0.0
        for i in range(muestras):
            avance = i / muestras
            frecuencia = f_inicial + (f_final - f_inicial) * avance
            fase += 2 * math.pi * frecuencia / self.tasa
            onda = math.sin(fase)
            if forma == "cuadrada":
                onda = 1.0 if onda >= 0 else -1.0
            onda = onda * (1 - ruido) + random.uniform(-1, 1) * ruido
            envolvente = min(1.0, i / 80) * (1 - avance) ** 1.5
            valor = int(onda * envolvente * volumen * 32767)
            datos += valor.to_bytes(2, "little", signed=True) * self.canales
        return pygame.mixer.Sound(buffer=bytes(datos))

    def crear_sonidos(self):
        self.sonidos = {
            "basica": self.tono(900, 500, 0.07, 0.18, "cuadrada"),
            "parabolica": self.tono(300, 700, 0.22, 0.30),
            "elipse": self.tono(500, 900, 0.35, 0.30, "seno", 0.1),
            "impacto_basica": self.tono(700, 400, 0.05, 0.15, "cuadrada", 0.4),
            "impacto_parabolica": self.tono(250, 120, 0.15, 0.35, "seno", 0.3),
            "impacto_elipse": self.tono(1000, 300, 0.25, 0.30, "seno", 0.25),
            "explosion": self.tono(200, 40, 0.35, 0.40, "seno", 0.7),
            "explosion_grande": self.tono(160, 30, 0.9, 0.55, "seno", 0.8),
            "dano": self.tono(180, 60, 0.30, 0.50, "cuadrada", 0.3),
            "fase": self.tono(440, 880, 0.5, 0.30),
            "alerta": self.tono(900, 300, 0.8, 0.35, "cuadrada"),
            "victoria": self.tono(400, 1200, 1.0, 0.35),
            "derrota": self.tono(400, 60, 1.2, 0.45, "cuadrada", 0.2),
        }
        self.musica = self.crear_fondo()

    def crear_fondo(self):
        duracion = 6.0
        muestras = int(self.tasa * duracion)
        datos = bytearray()
        for i in range(muestras):
            t = i / self.tasa
            temblor = 0.6 + 0.4 * math.sin(2 * math.pi * t / duracion * 2)
            onda = math.sin(2 * math.pi * 55 * t) + 0.6 * math.sin(2 * math.pi * 82.5 * t) * temblor
            valor = int(onda * 0.10 * 32767)
            datos += valor.to_bytes(2, "little", signed=True) * self.canales
        return pygame.mixer.Sound(buffer=bytes(datos))

    def reproducir(self, nombre, intervalo=0.0):
        if not self.activo or self.silencio or nombre not in self.sonidos:
            return
        ahora = pygame.time.get_ticks() / 1000.0
        if ahora - self.ultimo.get(nombre, -10.0) < intervalo:
            return
        self.ultimo[nombre] = ahora
        self.sonidos[nombre].play()

    def iniciar_fondo(self):
        if self.activo and self.musica is not None:
            self.musica.stop()
            self.musica.set_volume(0.0 if self.silencio else 1.0)
            self.musica.play(loops=-1)

    def detener_fondo(self):
        if self.activo and self.musica is not None:
            self.musica.stop()

    def alternar(self):
        self.silencio = not self.silencio
        if self.activo:
            if self.silencio:
                pygame.mixer.stop()
            elif self.musica is not None:
                self.iniciar_fondo()
