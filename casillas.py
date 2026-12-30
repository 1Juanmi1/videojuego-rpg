"""Ayudas para saber qué casillas del mapa están ocupadas."""
from ajustesjuego import TILE_SIZE


def casillas_de(*grupos):
    """Casillas que ocupan las entidades de uno o varios grupos."""
    return {
        (entidad.x // TILE_SIZE, entidad.y // TILE_SIZE)
        for grupo in grupos
        for entidad in grupo
    }


def casillas_de_rect(rect, margen=0):
    """Casillas cubiertas por un rectángulo alineado, con margen opcional."""
    return {
        (x, y)
        for y in range(rect.top // TILE_SIZE - margen, rect.bottom // TILE_SIZE + margen)
        for x in range(rect.left // TILE_SIZE - margen, rect.right // TILE_SIZE + margen)
    }
