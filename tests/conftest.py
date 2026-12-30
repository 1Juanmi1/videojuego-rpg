import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame
import pytest


@pytest.fixture(autouse=True)
def datos_temporales(tmp_path, monkeypatch):
    """Cada prueba usa su propia carpeta: nunca toca tu partida real."""
    import guardado

    monkeypatch.setattr(guardado, "ruta_datos_usuario", lambda: tmp_path)
    monkeypatch.setattr(guardado, "migrar_guardado_anterior", lambda _: None)
    try:
        import ajustes_usuario

        monkeypatch.setattr(ajustes_usuario, "ruta_datos_usuario", lambda: tmp_path)
    except ImportError:
        pass
    return tmp_path


@pytest.fixture
def ventana():
    pygame.init()
    return pygame.display.set_mode((1024, 768))


@pytest.fixture
def juego(ventana):
    from escenariojuego import EscenarioJuego

    nuevo = EscenarioJuego(ventana)
    pulsar(nuevo, pygame.K_RETURN)
    return nuevo


def pulsar(juego, tecla):
    juego.procesar_evento(pygame.event.Event(pygame.KEYDOWN, key=tecla))


def viajar(juego, destino):
    if juego.mapa.mundo_id != 1 and destino != 1:
        viajar(juego, 1)
    puerta = next(p for p in juego.mapa.puertas if p.destino == destino)
    assert juego.mundos.transicionar(juego.jugador, destino, puerta)
    juego._al_cambiar_mundo(destino)
