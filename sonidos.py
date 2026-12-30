"""Efectos de sonido generados por código, sin archivos de audio."""
from array import array
import math

import pygame

# nombre: tramos de (frecuencia inicial, frecuencia final, segundos)
_RECETAS = {
    "golpe": ((220, 90, 0.08),),
    "dano": ((130, 60, 0.16),),
    "cofre": ((520, 520, 0.08), (780, 780, 0.12)),
    "nivel": ((520, 520, 0.09), (660, 660, 0.09), (880, 880, 0.18)),
    "menu": ((440, 440, 0.05),),
}
_cache = {}
volumen = 0.7


def _crear(tramos):
    frecuencia, formato, canales = pygame.mixer.get_init()
    if formato != -16:
        return None
    muestras = array("h")
    fase = 0.0
    for inicio, fin, duracion in tramos:
        total = int(frecuencia * duracion)
        for i in range(total):
            avance = i / total
            fase += math.tau * (inicio + (fin - inicio) * avance) / frecuencia
            valor = int(9000 * (1 - avance) * math.sin(fase))
            muestras.extend([valor] * canales)
    return pygame.mixer.Sound(buffer=muestras.tobytes())


def reproducir(nombre):
    if not pygame.mixer.get_init() or volumen <= 0:
        return
    if nombre not in _cache:
        _cache[nombre] = _crear(_RECETAS[nombre])
    sonido = _cache[nombre]
    if sonido is not None:
        sonido.set_volume(volumen)
        sonido.play()
