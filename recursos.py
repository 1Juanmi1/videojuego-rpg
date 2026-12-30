from collections import Counter, deque
from functools import lru_cache
import logging
from pathlib import Path

import pygame

from ajustesjuego import RUTA_IMAGENES
from biomas import BIOMAS_POR_MUNDO


@lru_cache(maxsize=32)
def cargar_imagen(nombre):
    ruta = Path(RUTA_IMAGENES) / nombre
    try:
        return pygame.image.load(str(ruta)).convert_alpha()
    except (FileNotFoundError, pygame.error) as error:
        logging.warning("No se pudo cargar la imagen %s: %s", ruta, error)
        return None


@lru_cache(maxsize=64)
def cargar_sprite(
    nombre, ancho=None, alto=None, *, limpiar_tarjeta=False,
    categoria_sprite=None,
):
    original = cargar_imagen(nombre)
    if original is None:
        return None

    imagen = _quitar_fondo_uniforme(original)
    if limpiar_tarjeta:
        imagen = _quitar_fondo_tarjeta(imagen, categoria_sprite)
    factor = 1.0
    if ancho is not None:
        factor = min(factor, ancho / imagen.get_width())
    if alto is not None:
        factor = min(factor, alto / imagen.get_height())
    if factor != 1:
        dimensiones = (
            max(1, round(imagen.get_width() * factor)),
            max(1, round(imagen.get_height() * factor)),
        )
        imagen = pygame.transform.scale(imagen, dimensiones)
    return imagen


def cargar_sprite_bioma(
    mundo_id, categoria, variante=0, *, subcategoria=None,
    prefijo=None, ancho=None, alto=None, limpiar_tarjeta=None,
):
    bioma = BIOMAS_POR_MUNDO.get(mundo_id)
    if bioma is None:
        logging.warning("No hay bioma configurado para el mundo %s.", mundo_id)
        return None

    carpeta = Path(RUTA_IMAGENES) / "biomas" / bioma / categoria
    if subcategoria is not None:
        carpeta /= subcategoria
    patron = f"{prefijo}*.png" if prefijo else "*.png"
    archivos = sorted(
        archivo for archivo in carpeta.glob(patron)
        if not archivo.stem.endswith("_atlas")
    )
    hoja_preferida = {"npc": "hoja3", "enemigos": "hoja4"}.get(categoria)
    if hoja_preferida:
        preferidos = [
            archivo for archivo in archivos if hoja_preferida in archivo.name
        ]
        if preferidos:
            archivos = preferidos
    if not archivos:
        logging.warning(
            "No hay sprites de %s para el bioma %s en %s.",
            categoria, bioma, carpeta,
        )
        return None

    ruta = archivos[variante % len(archivos)]
    nombre_relativo = ruta.relative_to(Path(RUTA_IMAGENES)).as_posix()
    if limpiar_tarjeta is None:
        limpiar_tarjeta = categoria != "terreno"
    return cargar_sprite(
        nombre_relativo,
        ancho=ancho,
        alto=alto,
        limpiar_tarjeta=limpiar_tarjeta,
        categoria_sprite=categoria,
    )


@lru_cache(maxsize=32)
def cargar_sprites_atlas_mundo(mundo_id, categoria):
    carpeta = (
        Path(RUTA_IMAGENES)
        / "biomas"
        / "atlas_aplicado"
        / f"mundo_{mundo_id:02d}"
        / categoria
    )
    return tuple(
        imagen
        for ruta in sorted(carpeta.glob("*.png"))
        if (
            imagen := cargar_imagen(
                ruta.relative_to(Path(RUTA_IMAGENES)).as_posix()
            )
        ) is not None
    )


def _quitar_fondo_uniforme(superficie):
    ancho, alto = superficie.get_size()
    borde = [
        superficie.get_at((x, y))[:3]
        for x in range(ancho)
        for y in (0, alto - 1)
    ]
    borde.extend(
        superficie.get_at((x, y))[:3]
        for y in range(1, alto - 1)
        for x in (0, ancho - 1)
    )
    color_fondo = Counter(borde).most_common(1)[0][0]

    def es_fondo(x, y):
        pixel = superficie.get_at((x, y))
        return max(abs(pixel[indice] - color_fondo[indice]) for indice in range(3)) <= 24

    cola = deque()
    visitados = bytearray(ancho * alto)
    for x in range(ancho):
        cola.append((x, 0))
        cola.append((x, alto - 1))
    for y in range(alto):
        cola.append((0, y))
        cola.append((ancho - 1, y))

    while cola:
        x, y = cola.popleft()
        indice = y * ancho + x
        if visitados[indice] or not es_fondo(x, y):
            continue
        visitados[indice] = 1
        if x > 0:
            cola.append((x - 1, y))
        if x + 1 < ancho:
            cola.append((x + 1, y))
        if y > 0:
            cola.append((x, y - 1))
        if y + 1 < alto:
            cola.append((x, y + 1))

    imagen = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for y in range(alto):
        for x in range(ancho):
            color = superficie.get_at((x, y))
            if not visitados[y * ancho + x]:
                imagen.set_at((x, y), color)
    return imagen


def _quitar_fondo_tarjeta(superficie, categoria):
    ancho, alto = superficie.get_size()
    imagen = superficie.copy()
    semillas = [
        (x, y)
        for x in (
            max(1, round(ancho * (0.1 if categoria == "casas" else 0.16))),
            min(ancho - 2, round(ancho * (0.9 if categoria == "casas" else 0.84))),
        )
        for y in (
            (min(alto - 2, round(alto * 0.88)),)
            if categoria == "casas" else (
                max(1, round(alto * 0.25)),
                alto // 2,
                min(alto - 2, round(alto * 0.75)),
                min(alto - 2, round(alto * 0.9)),
            )
        )
    ]
    fondos = {
        imagen.get_at(semilla)[:3]
        for semilla in semillas
        if imagen.get_at(semilla).a
    }

    for color_fondo in fondos:
        semillas_color = [
            semilla for semilla in semillas
            if imagen.get_at(semilla).a
            and max(
                abs(imagen.get_at(semilla)[indice] - color_fondo[indice])
                for indice in range(3)
            ) <= 30
        ]
        if not semillas_color:
            continue

        cola = deque(semillas_color)
        visitados = bytearray(ancho * alto)
        componente = []
        while cola:
            x, y = cola.popleft()
            indice = y * ancho + x
            if visitados[indice]:
                continue
            visitados[indice] = 1
            color = imagen.get_at((x, y))
            if color.a == 0 or max(
                abs(color[indice_color] - color_fondo[indice_color])
                for indice_color in range(3)
            ) > 30:
                continue
            componente.append((x, y))
            if x > 0:
                cola.append((x - 1, y))
            if x + 1 < ancho:
                cola.append((x + 1, y))
            if y > 0:
                cola.append((x, y - 1))
            if y + 1 < alto:
                cola.append((x, y + 1))

        if len(componente) > ancho * alto * 0.03:
            for x, y in componente:
                imagen.set_at((x, y), (0, 0, 0, 0))

    margen_x = round(ancho * (
        0.13 if categoria == "npc"
        else 0.12 if categoria == "terreno"
        else 0.08 if categoria == "casas"
        else 0.06
    ))
    margen_arriba = round(alto * (0.08 if categoria == "npc" else 0.06))
    margen_abajo = round(alto * (
        0.16 if categoria in ("npc", "casas")
        else 0.12 if categoria == "terreno"
        else 0.06
    ))
    recorte = pygame.Rect(
        margen_x,
        margen_arriba,
        ancho - margen_x * 2,
        alto - margen_arriba - margen_abajo,
    )
    imagen = imagen.subsurface(recorte).copy()

    if categoria in ("npc", "casas"):
        umbral = ancho * (0.6 if categoria == "npc" else 0.85)
        for y in range(round(imagen.get_height() * 0.65), imagen.get_height()):
            if sum(
                imagen.get_at((x, y)).a > 0
                for x in range(imagen.get_width())
            ) >= umbral:
                for x in range(imagen.get_width()):
                    imagen.set_at((x, y), (0, 0, 0, 0))

    limites = imagen.get_bounding_rect()
    if limites.width == 0 or limites.height == 0:
        return imagen
    return imagen.subsurface(limites).copy()
