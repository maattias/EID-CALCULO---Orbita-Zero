import math

ANCHO, ALTO = 1280, 720
FPS = 60

CAMPO_ARRIBA = 50
CAMPO_ABAJO = ALTO - 72
CAMPO_IZQUIERDA = 0
CAMPO_DERECHA = ANCHO

COLOR_FONDO = (6, 10, 18)
PANEL = (10, 18, 28)
GRIS = (84, 104, 116)
BLANCO = (226, 238, 244)
VERDE = (120, 255, 170)
AMBAR = (255, 176, 64)
CIAN = (90, 205, 235)
ROSA = (232, 112, 196)
LIMA = (196, 232, 92)
CORAL = (255, 84, 92)
VIOLETA = (190, 140, 255)
AZUL_BALA = (210, 240, 255)

VIDA_NAVE = 60
VELOCIDAD_NAVE = 340.0
RADIO_NAVE = 13
TIEMPO_INVULNERABLE = 1.2
CURACION_ENTRE_OLEADAS = 20

BASICA_VELOCIDAD = 900.0
BASICA_DANO = 1
BASICA_RADIO = 4

PARABOLA_DISTANCIA = 260.0
PARABOLA_ALTURA = 360.0
PARABOLA_P = PARABOLA_DISTANCIA ** 2 / (4 * PARABOLA_ALTURA)
PARABOLA_VX = 420.0
PARABOLA_DANO = 10
PARABOLA_RECARGA = 0.6
PARABOLA_RADIO = 8

ELIPSE_A = 120.0
ELIPSE_B = 220.0
ELIPSE_C = math.sqrt(ELIPSE_B ** 2 - ELIPSE_A ** 2)
ELIPSE_OMEGA = 3.4
ELIPSE_DURACION = 2 * math.pi / ELIPSE_OMEGA
ELIPSE_DANO = 20
ELIPSE_RECARGA = 1.6
ELIPSE_RADIO = 11

ARMAS = [
    ("basica", "BÁSICA", "1"),
    ("parabolica", "PARABÓLICA", "2"),
    ("elipse", "ELÍPTICA", "3"),
]
COLOR_ARMA = {"basica": AZUL_BALA, "parabolica": AMBAR, "elipse": VIOLETA}
DANO_ARMA = {"basica": BASICA_DANO, "parabolica": PARABOLA_DANO, "elipse": ELIPSE_DANO}
RECARGA_ARMA = {"parabolica": PARABOLA_RECARGA, "elipse": ELIPSE_RECARGA}

TIPOS = {
    1: dict(nombre="DRON", radio=20, vida=20, dano_contacto=12, dano_bala=6, puntos=100,
            color=CIAN, velocidad=230.0, intervalo=2.6, vel_bala=260.0, apunta=False,
            A=40.0, B=0.012, C=math.pi / 6, D=140.0),
    2: dict(nombre="CENTINELA", radio=28, vida=40, dano_contacto=20, dano_bala=10, puntos=250,
            color=ROSA, velocidad=150.0, intervalo=2.6, vel_bala=290.0, apunta=True,
            A=70.0, B=0.007, C=math.pi / 3, D=255.0),
    3: dict(nombre="ACECHADOR", radio=34, vida=60, dano_contacto=30, dano_bala=15, puntos=400,
            color=LIMA, velocidad=165.0, intervalo=2.2, vel_bala=330.0, apunta=True,
            A=170.0, B=0.016, C=math.pi / 2, D=370.0),
    4: dict(nombre="EL FARO", radio=78, vida=600, dano_contacto=60, dano_bala=20, puntos=3000,
            color=CORAL, velocidad=110.0, intervalo=1.4, vel_bala=320.0, apunta=True,
            A=55.0, B=0.004, C=2 * math.pi / 3, D=190.0),
}


def tren(tipo, lado, inicio, cantidad, separacion):
    return [(inicio + separacion * k, tipo, lado) for k in range(cantidad)]


FASES = [
    dict(nombre="OLEADA 1", detalle="Ecos en el sector",
         cola=sorted(tren(1, "izq", 1.0, 5, 0.8) + tren(1, "der", 6.0, 4, 0.8))),
    dict(nombre="OLEADA 2", detalle="Centinelas en formación",
         cola=sorted(tren(1, "izq", 1.0, 4, 0.8) + tren(2, "der", 2.0, 2, 1.8) +
                     tren(2, "izq", 8.0, 2, 1.8) + tren(1, "der", 10.0, 3, 0.8))),
    dict(nombre="OLEADA 3", detalle="Acechadores detectados",
         cola=sorted(tren(3, "izq", 1.0, 2, 1.6) + tren(1, "der", 2.0, 4, 0.8) +
                     tren(2, "izq", 6.0, 2, 1.8) + tren(3, "der", 9.0, 2, 1.6) +
                     tren(1, "izq", 13.0, 3, 0.8))),
    dict(nombre="FASE FINAL", detalle="La fuente de la señal: EL FARO",
         cola=sorted([(0.5, 4, "der")] + tren(1, "izq", 3.0, 3, 0.8) +
                     tren(2, "der", 10.0, 2, 1.8) + tren(1, "izq", 18.0, 3, 0.8))),
]
