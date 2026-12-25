import ctypes
import sys

import pygame

from ajustes import ANCHO, ALTO, FPS
from juego import Juego


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.RESIZABLE)
    pygame.display.set_caption("ÓRBITA CERO: Última Señal")
    if sys.platform == "win32":
        ventana = pygame.display.get_wm_info().get("window")
        if ventana:
            ctypes.windll.user32.ShowWindow(ventana, 3)
    juego = Juego(pantalla)
    reloj = pygame.time.Clock()
    while juego.ejecutando:
        dt = min(reloj.tick(FPS) / 1000.0, 0.05)
        for evento in pygame.event.get():
            juego.manejar_evento(evento)
        juego.actualizar(dt, pygame.key.get_pressed())
        juego.dibujar()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
