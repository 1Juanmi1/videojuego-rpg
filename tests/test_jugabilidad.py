import collections

import pygame

from batallas import Batalla
from conftest import pulsar, viajar
from enemigos import Enemigo


def golpe(juego, tipo):
    juego.jugador.vida = juego.jugador.vida_maxima
    batalla = Batalla(juego.jugador, Enemigo(tipo, 0, 0, 1), juego.mensajes,
                      juego.sistema_misiones)
    batalla.siguiente_ataque_enemigo = 0
    batalla.actualizar(10, collections.defaultdict(bool))
    return juego.jugador.vida_maxima - juego.jugador.vida


def test_cada_enemigo_pega_distinto(juego):
    assert golpe(juego, "babosa_verde") < golpe(juego, "ogro") < golpe(juego, "jefe_final")


def test_subir_de_nivel_da_vida(juego):
    juego.jugador.sistema_niveles.agregar_experiencia(juego.jugador, 100)
    assert juego.jugador.vida_maxima == 108


def test_pausa_detiene_el_juego_y_permite_salir(juego):
    pulsar(juego, pygame.K_ESCAPE)
    assert juego.pausa.abierto
    antes = [(e.x, e.y) for e in juego.mapa.enemigos]
    for _ in range(200):
        juego.actualizar(16)
    assert antes == [(e.x, e.y) for e in juego.mapa.enemigos]
    pulsar(juego, pygame.K_UP)
    pulsar(juego, pygame.K_RETURN)
    assert juego.salir


def test_enemigos_se_mueven_sin_salirse_de_su_zona(juego):
    juego.jugador.x, juego.jugador.y = -5000, -5000
    for _ in range(2000):
        for enemigo in juego.mapa.enemigos:
            enemigo.mover(juego.mapa, juego.jugador, 16)
    assert any((e.x, e.y) != e.origen for e in juego.mapa.enemigos)
    for e in juego.mapa.enemigos:
        assert max(abs(e.x - e.origen[0]), abs(e.y - e.origen[1])) <= 120
        assert isinstance(e.x, int)


def test_tesoro_del_castillo_se_entrega_una_vez(juego):
    viajar(juego, 2)
    juego.mapa.castillo.desbloquear()
    juego._entrar_sala_castillo()
    juego.jugador.x, juego.jugador.y = juego._rect_tesoro_sala().topleft
    xp = juego.jugador.experiencia_total
    pulsar(juego, pygame.K_e)
    assert juego.jugador.experiencia_total > xp
    pulsar(juego, pygame.K_e)
    assert not juego.en_sala_castillo
