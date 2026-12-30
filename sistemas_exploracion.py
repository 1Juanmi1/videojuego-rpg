import random

import pygame

from ajustesjuego import TILE_SIZE


class SistemaObjetosOcultos:
    def __init__(self):
        self._ultimo_intento = {}
        self._ultimo_aviso = {}

    def actualizar(self, personaje, objetos, mensajes, companero=None, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        centro = pygame.Vector2(
            personaje.x + personaje.ancho / 2,
            personaje.y + personaje.alto / 2,
        )
        for objeto in objetos:
            if not objeto.oculto or objeto.recogido:
                continue
            if getattr(objeto, "revelar_solo_jefe", False):
                continue
            ubicacion = pygame.Vector2(objeto.x + 15, objeto.y + 15)
            distancia = centro.distance_to(ubicacion)
            if distancia > 2.5 * TILE_SIZE:
                continue

            ultima_pista = self._ultimo_aviso.get(objeto)
            if (
                companero and distancia <= 2 * TILE_SIZE
                and (ultima_pista is None or ahora - ultima_pista >= 12000)
            ):
                if random.random() < 0.45:
                    companero.reaccionar_a_oculto(ahora)
                    self._ultimo_aviso[objeto] = ahora

            ultimo_intento = self._ultimo_intento.get(objeto, -3000)
            if ahora - ultimo_intento < 2500:
                continue
            self._ultimo_intento[objeto] = ahora
            probabilidad = (
                0.42
                if companero and distancia <= 2 * TILE_SIZE
                else 0.16
            )
            if random.random() >= probabilidad:
                continue

            objeto.oculto = False
            encontrado = (
                "un cofre oculto"
                if hasattr(objeto, "contenido")
                else "algo oculto"
                if hasattr(objeto, "vivo")
                else objeto.nombre
            )
            mensajes.agregar(
                f"¡Encontraste {encontrado}! Acércate y pulsa E para abrirlo."
            )
            break


class EventoAbsurdo:
    FRASES = (
        "Una gallina invisible acaba de pasar corriendo.",
        "Escuchaste un ruido extraño... probablemente fue una piedra.",
        "Por alguna razón, el viento huele a sopa.",
    )

    def __init__(self):
        self._proximo_evento = pygame.time.get_ticks() + random.randint(90000, 150000)

    def actualizar(self, mensajes, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if ahora < self._proximo_evento:
            return False
        mensajes.agregar(random.choice(self.FRASES))
        self._proximo_evento = ahora + random.randint(90000, 150000)
        return True
