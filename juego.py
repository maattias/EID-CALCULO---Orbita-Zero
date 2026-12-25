import random

import pygame

from ajustes import (ANCHO, ALTO, CAMPO_ARRIBA, CAMPO_ABAJO, CAMPO_IZQUIERDA, CAMPO_DERECHA,
                     COLOR_FONDO, PANEL, GRIS, BLANCO, VERDE, AMBAR, CORAL, VIDA_NAVE, RADIO_NAVE,
                     TIEMPO_INVULNERABLE, CURACION_ENTRE_OLEADAS, BASICA_DANO, PARABOLA_DISTANCIA,
                     PARABOLA_P, PARABOLA_VX, PARABOLA_DANO, PARABOLA_RECARGA, ELIPSE_C,
                     ELIPSE_DURACION, ELIPSE_DANO, ELIPSE_RECARGA, ARMAS, COLOR_ARMA, DANO_ARMA,
                     RECARGA_ARMA, TIPOS, FASES)
from matematica import (sinusoide, vertice_parabola, posicion_parabolica, centro_elipse,
                        posicion_eliptica, hay_colision)
from graficos.dibujo import atenuar
from graficos.efectos import Chispa, Anillo
from graficos.fondo import Fondo
from entidades.nave import Nave
from entidades.enemigos import Enemigo, choque_entre_enemigos
from sonido import Sonidos


class Juego:
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.lienzo = pygame.Surface((ANCHO, ALTO))
        self.campo = pygame.Rect(CAMPO_IZQUIERDA, CAMPO_ARRIBA, CAMPO_DERECHA - CAMPO_IZQUIERDA, CAMPO_ABAJO - CAMPO_ARRIBA)
        self.velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        self.velo.fill((4, 8, 14, 190))
        nombres = "dejavusansmono,consolas,couriernew,liberationmono,monospace"
        self.f_peq = pygame.font.SysFont(nombres, 15, bold=True)
        self.f_med = pygame.font.SysFont(nombres, 21, bold=True)
        self.f_gran = pygame.font.SysFont(nombres, 46, bold=True)
        self.f_titulo = pygame.font.SysFont(nombres, 84, bold=True)
        self.fondo = Fondo()
        self.sonido = Sonidos()
        self.nave = Nave()
        self.ejecutando = True
        self.tiempo = 0.0
        self.nueva_partida(False)
        self.estado = "menu"

    def nueva_partida(self, con_sonido=True):
        self.nave.reiniciar()
        self.enemigos = []
        self.proyectiles = []
        self.balas_enemigas = []
        self.efectos = []
        self.puntos = 0
        self.fase = 0
        self.cola = list(FASES[0]["cola"])
        self.reloj_fase = 0.0
        self.aviso = 2.6
        self.temblor = 0.0
        self.fin = None
        self.retardo_fin = 0.0
        self.tiempo_partida = 0.0
        self.pausa = False
        self.estado = "jugando"
        if con_sonido:
            self.sonido.iniciar_fondo()
            self.sonido.reproducir("fase")

    def manejar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.ejecutando = False
            return
        if evento.type != pygame.KEYDOWN:
            return
        tecla = evento.key
        if tecla == pygame.K_m:
            self.sonido.alternar()
        if self.estado == "menu":
            if tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.nueva_partida()
            elif tecla == pygame.K_ESCAPE:
                self.ejecutando = False
        elif self.estado in ("victoria", "derrota"):
            if tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                self.nueva_partida()
            elif tecla == pygame.K_ESCAPE:
                self.estado = "menu"
                self.sonido.detener_fondo()
        elif self.estado == "jugando":
            if tecla == pygame.K_p:
                self.pausa = not self.pausa
            elif tecla == pygame.K_ESCAPE:
                self.estado = "menu"
                self.sonido.detener_fondo()
            elif tecla in (pygame.K_1, pygame.K_KP1):
                self.nave.arma = "basica"
            elif tecla in (pygame.K_2, pygame.K_KP2):
                self.nave.arma = "parabolica"
            elif tecla in (pygame.K_3, pygame.K_KP3):
                self.nave.arma = "elipse"

    def explosion(self, x, y, color, grande=False):
        self.sonido.reproducir("explosion_grande" if grande else "explosion", 0.05)
        cantidad = 34 if grande else 14
        for _ in range(cantidad):
            self.efectos.append(Chispa(x, y, color, 360 if grande else 260, 0.7 if grande else 0.45))
        self.efectos.append(Anillo(x, y, 8, 120 if grande else 46, color, 0.6 if grande else 0.4, 3))
        if grande:
            self.efectos.append(Anillo(x, y, 4, 70, BLANCO, 0.45, 2))

    def efecto_impacto(self, tipo, x, y):
        color = COLOR_ARMA[tipo]
        self.sonido.reproducir("impacto_" + tipo, 0.05 if tipo == "basica" else 0.0)
        if tipo == "basica":
            for _ in range(3):
                self.efectos.append(Chispa(x, y, color, 180, 0.25))
        elif tipo == "parabolica":
            self.efectos.append(Anillo(x, y, 6, 40, color, 0.35, 3))
            for _ in range(8):
                self.efectos.append(Chispa(x, y, color, 260, 0.4))
        else:
            self.efectos.append(Anillo(x, y, 8, 54, color, 0.45, 3))
            self.efectos.append(Anillo(x, y, 4, 30, BLANCO, 0.3, 1))
            for _ in range(12):
                self.efectos.append(Chispa(x, y, color, 300, 0.5))

    def dano_a_la_nave(self, cantidad):
        nave = self.nave
        nave.vida = max(0, nave.vida - cantidad)
        nave.invulnerable = TIEMPO_INVULNERABLE
        self.temblor = 0.25
        self.sonido.reproducir("dano")
        self.efectos.append(Anillo(nave.x, nave.y, 10, 46, CORAL, 0.35, 3))
        if nave.vida == 0:
            self.explosion(nave.x, nave.y, VERDE, True)
            self.fin = "derrota"
            self.retardo_fin = 1.2
            self.sonido.detener_fondo()
            self.sonido.reproducir("derrota")

    def entrada_libre(self, tipo, lado):
        radio = TIPOS[tipo]["radio"]
        x = CAMPO_IZQUIERDA - radio if lado == "izq" else CAMPO_DERECHA + radio
        d = TIPOS[tipo]
        y = sinusoide(d["A"], d["B"], d["C"], d["D"], x)
        for e in self.enemigos:
            if hay_colision(x, y, radio + 30, e.x, e.y, e.radio):
                return False
        return True

    def actualizar(self, dt, teclas):
        self.tiempo += dt
        self.fondo.actualizar(dt)
        if self.estado == "menu":
            return
        if self.estado in ("victoria", "derrota"):
            self.efectos = [e for e in self.efectos if e.actualizar(dt)]
            return
        if self.pausa:
            return
        self.tiempo_partida += dt
        self.efectos = [e for e in self.efectos if e.actualizar(dt)]
        self.temblor = max(0.0, self.temblor - dt)
        nave = self.nave
        nave.actualizar_tiempos(dt)

        if self.fin is None:
            nave.mover(teclas, dt)
            if teclas[pygame.K_SPACE]:
                nuevos = nave.disparar()
                self.proyectiles.extend(nuevos)
                if nuevos:
                    self.sonido.reproducir(nave.arma, 0.09 if nave.arma == "basica" else 0.0)

        if self.aviso > 0:
            self.aviso -= dt
        elif self.fin is None:
            self.reloj_fase += dt
            while self.cola and self.cola[0][0] <= self.reloj_fase:
                _, tipo, lado = self.cola[0]
                if not self.entrada_libre(tipo, lado):
                    break
                self.cola.pop(0)
                self.enemigos.append(Enemigo(tipo, lado))

        for enemigo in self.enemigos:
            enemigo.mover(dt)
            if self.fin is None:
                self.balas_enemigas.extend(enemigo.disparar(nave, dt))
        for i in range(len(self.enemigos)):
            for j in range(i + 1, len(self.enemigos)):
                choque_entre_enemigos(self.enemigos[i], self.enemigos[j], dt)
        for proyectil in self.proyectiles:
            proyectil.actualizar(dt)
        for bala in self.balas_enemigas:
            bala.actualizar(dt)

        self.resolver_impactos()
        if self.fin is None and nave.invulnerable <= 0:
            self.resolver_danos_nave()

        self.enemigos = [e for e in self.enemigos if not e.muerto]
        self.proyectiles = [p for p in self.proyectiles if p.vivo]
        self.balas_enemigas = [b for b in self.balas_enemigas if b.vivo]
        self.avanzar_fase()

        if self.fin is not None:
            self.retardo_fin -= dt
            if self.retardo_fin <= 0:
                self.estado = self.fin

    def resolver_impactos(self):
        for proyectil in self.proyectiles:
            if not proyectil.vivo:
                continue
            for enemigo in self.enemigos:
                if enemigo.muerto or not enemigo.visible or enemigo.ident in proyectil.impactados:
                    continue
                if hay_colision(proyectil.x, proyectil.y, proyectil.radio, enemigo.x, enemigo.y, enemigo.radio):
                    proyectil.impactados.add(enemigo.ident)
                    enemigo.recibir_dano(proyectil.dano)
                    self.efecto_impacto(proyectil.tipo, proyectil.x, proyectil.y)
                    if enemigo.muerto:
                        self.puntos += enemigo.datos["puntos"]
                        self.explosion(enemigo.x, enemigo.y, enemigo.datos["color"], enemigo.tipo == 4)
                        self.temblor = max(self.temblor, 0.35 if enemigo.tipo == 4 else 0.1)
                    if proyectil.tipo != "elipse":
                        proyectil.vivo = False
                        break

    def resolver_danos_nave(self):
        nave = self.nave
        for enemigo in self.enemigos:
            if enemigo.muerto or not enemigo.visible:
                continue
            if hay_colision(nave.x, nave.y, RADIO_NAVE, enemigo.x, enemigo.y, enemigo.radio):
                self.dano_a_la_nave(enemigo.datos["dano_contacto"])
                return
        for bala in self.balas_enemigas:
            if bala.vivo and hay_colision(nave.x, nave.y, RADIO_NAVE, bala.x, bala.y, bala.radio):
                bala.vivo = False
                self.dano_a_la_nave(bala.dano)
                return

    def avanzar_fase(self):
        if self.fin is not None or self.aviso > 0 or self.cola or self.enemigos:
            return
        if self.fase == len(FASES) - 1:
            self.fin = "victoria"
            self.retardo_fin = 1.4
            self.sonido.detener_fondo()
            self.sonido.reproducir("victoria")
            return
        self.fase += 1
        self.cola = list(FASES[self.fase]["cola"])
        self.reloj_fase = 0.0
        self.aviso = 2.6
        self.sonido.reproducir("alerta" if self.fase == len(FASES) - 1 else "fase")
        self.balas_enemigas = []
        self.nave.vida = min(VIDA_NAVE, self.nave.vida + CURACION_ENTRE_OLEADAS)

    def texto(self, sup, fuente, cadena, color, pos, ancla="izq"):
        imagen = fuente.render(cadena, True, color)
        rect = imagen.get_rect()
        atributo = {"izq": "topleft", "centro": "midtop", "der": "topright", "mid": "center"}[ancla]
        setattr(rect, atributo, pos)
        sup.blit(imagen, rect)
        return rect

    def dibujar(self):
        sup = self.lienzo
        self.fondo.dibujar(sup)
        if self.estado == "menu":
            self.dibujar_menu(sup)
        else:
            self.dibujar_partida(sup)
            if self.estado == "victoria":
                self.dibujar_final(sup, "SEÑAL SILENCIADA", VERDE, "El sector vuelve a estar en calma.")
            elif self.estado == "derrota":
                self.dibujar_final(sup, "CONTACTO PERDIDO", CORAL, "La exploradora fue destruida.")
        desplazamiento = (0, 0)
        if self.temblor > 0 and self.estado == "jugando":
            fuerza = int(5 * min(1.0, self.temblor / 0.25)) + 1
            desplazamiento = (random.randint(-fuerza, fuerza), random.randint(-fuerza, fuerza))
        self.pantalla.fill(COLOR_FONDO)
        ancho, alto = self.pantalla.get_size()
        if (ancho, alto) == sup.get_size():
            self.pantalla.blit(sup, desplazamiento)
        else:
            imagen = pygame.transform.scale(sup, (ancho, alto))
            escala_x, escala_y = ancho / ANCHO, alto / ALTO
            destino = (round(desplazamiento[0] * escala_x), round(desplazamiento[1] * escala_y))
            self.pantalla.blit(imagen, destino)

    def dibujar_partida(self, sup):
        sup.set_clip(self.campo)
        for bala in self.balas_enemigas:
            bala.dibujar(sup)
        for enemigo in self.enemigos:
            if enemigo.visible:
                enemigo.dibujar(sup)
        self.dibujar_guia(sup)
        for proyectil in self.proyectiles:
            proyectil.dibujar(sup)
        if self.fin != "derrota":
            self.nave.dibujar(sup, self.tiempo)
        for efecto in self.efectos:
            efecto.dibujar(sup)
        sup.set_clip(None)
        self.dibujar_hud(sup)
        self.dibujar_aviso(sup)
        if self.pausa:
            sup.blit(self.velo, (0, 0))
            self.texto(sup, self.f_gran, "PAUSA", BLANCO, (ANCHO // 2, ALTO // 2), "mid")

    def marca(self, sup, x, y, color):
        pygame.draw.line(sup, color, (x - 5, y), (x + 5, y), 1)
        pygame.draw.line(sup, color, (x, y - 5), (x, y + 5), 1)

    def dibujar_guia(self, sup):
        nave = self.nave
        if nave.arma == "basica" or self.fin is not None:
            return
        listo = nave.recarga[nave.arma] <= 0
        color = atenuar(COLOR_ARMA[nave.arma] if listo else GRIS, 0.55)
        x0, y0 = nave.x, nave.y - 20
        if nave.arma == "parabolica":
            duracion = 2 * PARABOLA_DISTANCIA / PARABOLA_VX
            for k in range(1, 26, 2):
                px, py = posicion_parabolica(x0, y0, nave.orientacion, duracion * k / 24)
                pygame.draw.circle(sup, color, (int(px), int(py)), 2)
            h, k = vertice_parabola(x0, y0, nave.orientacion)
            self.marca(sup, h, k, color)
            self.marca(sup, h, k + PARABOLA_P, color)
        else:
            for k in range(0, 36, 2):
                px, py = posicion_eliptica(x0, y0, nave.orientacion, ELIPSE_DURACION * k / 36)
                pygame.draw.circle(sup, color, (int(px), int(py)), 2)
            h, k = centro_elipse(x0, y0)
            self.marca(sup, h, k - ELIPSE_C, color)
            self.marca(sup, h, k + ELIPSE_C, color)

    def dibujar_hud(self, sup):
        nave = self.nave
        pygame.draw.rect(sup, PANEL, (0, 0, ANCHO, CAMPO_ARRIBA))
        pygame.draw.rect(sup, PANEL, (0, CAMPO_ABAJO, ANCHO, ALTO - CAMPO_ABAJO))
        pygame.draw.rect(sup, GRIS, self.campo, 1)

        self.texto(sup, self.f_peq, "INTEGRIDAD", GRIS, (20, 6))
        pygame.draw.rect(sup, GRIS, (20, 26, 264, 14), 1)
        proporcion = nave.vida / VIDA_NAVE
        color_vida = VERDE if proporcion > 0.5 else (AMBAR if proporcion > 0.25 else CORAL)
        pygame.draw.rect(sup, color_vida, (22, 28, int(260 * proporcion), 10))
        self.texto(sup, self.f_peq, "%d/%d" % (nave.vida, VIDA_NAVE), BLANCO, (294, 24))
        etiqueta = "FASE %d/%d  %s" % (self.fase + 1, len(FASES), FASES[self.fase]["nombre"])
        self.texto(sup, self.f_med, etiqueta, BLANCO, (ANCHO // 2, 12), "centro")
        self.texto(sup, self.f_peq, "PUNTOS", GRIS, (ANCHO - 20, 6), "der")
        self.texto(sup, self.f_med, "%06d" % self.puntos, AMBAR, (ANCHO - 20, 22), "der")

        base_x, base_y = 20, CAMPO_ABAJO + 9
        for i, (clave, nombre, tecla) in enumerate(ARMAS):
            rect = pygame.Rect(base_x + i * 194, base_y, 186, 54)
            activa = nave.arma == clave
            color = COLOR_ARMA[clave] if activa else GRIS
            pygame.draw.rect(sup, PANEL, rect)
            pygame.draw.rect(sup, color, rect, 2 if activa else 1)
            self.texto(sup, self.f_peq, "[%s] %s" % (tecla, nombre), color, (rect.x + 8, rect.y + 6))
            if clave == "basica":
                self.texto(sup, self.f_peq, "DAÑO %d  SIN LÍMITE" % DANO_ARMA[clave], GRIS, (rect.x + 8, rect.y + 30))
            else:
                carga = 1.0 - nave.recarga[clave] / RECARGA_ARMA[clave]
                self.texto(sup, self.f_peq, "DAÑO %d" % DANO_ARMA[clave], GRIS, (rect.x + 8, rect.y + 28))
                pygame.draw.rect(sup, GRIS, (rect.x + 86, rect.y + 32, 90, 10), 1)
                pygame.draw.rect(sup, COLOR_ARMA[clave] if carga >= 1 else GRIS, (rect.x + 88, rect.y + 34, int(86 * carga), 6))

        jefe = None
        for enemigo in self.enemigos:
            if enemigo.tipo == 4:
                jefe = enemigo
        x0, ancho = 630, 630
        if jefe is not None:
            self.texto(sup, self.f_peq, "EL FARO  %d/%d" % (jefe.vida, jefe.vida_max), CORAL, (x0, base_y + 4))
            pygame.draw.rect(sup, CORAL, (x0, base_y + 26, ancho, 14), 1)
            pygame.draw.rect(sup, CORAL, (x0 + 2, base_y + 28, int((ancho - 4) * jefe.vida / jefe.vida_max), 10))
            pygame.draw.line(sup, BLANCO, (x0 + ancho // 2, base_y + 24), (x0 + ancho // 2, base_y + 42), 1)
        else:
            restantes = len(self.cola) + len(self.enemigos)
            self.texto(sup, self.f_med, "ENEMIGOS RESTANTES: %d" % restantes, GRIS, (ANCHO - 20, base_y + 14), "der")

    def dibujar_aviso(self, sup):
        if self.aviso <= 0 or self.fin is not None:
            return
        es_final = self.fase == len(FASES) - 1
        color = CORAL if es_final else VERDE
        if es_final and int(self.tiempo * 6) % 2 == 0:
            color = BLANCO
        self.texto(sup, self.f_gran, FASES[self.fase]["nombre"], color, (ANCHO // 2, ALTO // 2 - 70), "mid")
        detalle = ("ALERTA: " if es_final else "") + FASES[self.fase]["detalle"]
        self.texto(sup, self.f_med, detalle, BLANCO, (ANCHO // 2, ALTO // 2 - 25), "mid")

    def dibujar_menu(self, sup):
        centro = ANCHO // 2
        self.texto(sup, self.f_titulo, "ÓRBITA CERO", VERDE, (centro, 60), "centro")
        self.texto(sup, self.f_med, "Ú L T I M A   S E Ñ A L", AMBAR, (centro, 158), "centro")
        premisa = ["Año 2187. La estación Faro-9 emite una señal que nadie programó.",
                   "Pilotea la exploradora KESTREL, cruza tres oleadas y silencia",
                   "la fuente antes de que el sector orbital se cierre."]
        for i, linea in enumerate(premisa):
            self.texto(sup, self.f_peq, linea, BLANCO, (centro, 210 + i * 22), "centro")
        pygame.draw.line(sup, GRIS, (centro - 340, 292), (centro + 340, 292), 1)
        controles = [("FLECHAS", "mover la nave", BLANCO),
                     ("ESPACIO", "disparar (mantener presionado)", BLANCO),
                     ("1", "Básica: daño %d, sin límite" % BASICA_DANO, COLOR_ARMA["basica"]),
                     ("2", "Parabólica: daño %d, recarga %.1f s" % (PARABOLA_DANO, PARABOLA_RECARGA), COLOR_ARMA["parabolica"]),
                     ("3", "Elíptica: daño %d, recarga %.1f s" % (ELIPSE_DANO, ELIPSE_RECARGA), COLOR_ARMA["elipse"]),
                     ("P / ESC", "pausa / volver al menú", BLANCO),
                     ("M", "activar o silenciar el sonido", BLANCO)]
        for i, (tecla, descripcion, color) in enumerate(controles):
            y = 310 + i * 30
            self.texto(sup, self.f_med, tecla, color, (centro - 330, y))
            self.texto(sup, self.f_med, descripcion, BLANCO, (centro - 160, y))
        x = centro - 390
        for tipo in (1, 2, 3, 4):
            d = TIPOS[tipo]
            self.texto(sup, self.f_peq, d["nombre"], d["color"], (x + (tipo - 1) * 200 + 90, 540), "centro")
            self.texto(sup, self.f_peq, "vida %d" % d["vida"], GRIS, (x + (tipo - 1) * 200 + 90, 560), "centro")
        if int(self.tiempo * 2) % 2 == 0:
            self.texto(sup, self.f_med, "ENTER  para iniciar", VERDE, (centro, 610), "centro")

    def dibujar_final(self, sup, titulo, color, subtitulo):
        sup.blit(self.velo, (0, 0))
        centro = ANCHO // 2
        self.texto(sup, self.f_titulo, titulo, color, (centro, 210), "centro")
        self.texto(sup, self.f_med, subtitulo, BLANCO, (centro, 320), "centro")
        minutos, segundos = divmod(int(self.tiempo_partida), 60)
        self.texto(sup, self.f_med, "Puntos: %06d    Tiempo: %02d:%02d" % (self.puntos, minutos, segundos),
                   AMBAR, (centro, 380), "centro")
        self.texto(sup, self.f_med, "ENTER o R: reiniciar    ESC: menú", GRIS, (centro, 460), "centro")
