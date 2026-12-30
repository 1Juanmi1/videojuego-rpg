from dataclasses import dataclass
import random

import pygame

from ajustesjuego import TILE_SIZE
from biomas import BIOMAS_POR_MUNDO
from recursos import cargar_sprite, cargar_sprite_bioma


@dataclass(frozen=True)
class TipoEnemigo:
    id: str
    nombre: str
    categoria: str
    vida_maxima: int
    color: tuple[int, int, int]
    experiencia: int
    ataques_por_segundo: float
    nivel: int = 1


TIPOS_ENEMIGOS = {
    "babosa_verde": TipoEnemigo("babosa_verde", "Babosa verde", "debil", 4, (55, 200, 75), 10, 0.7),
    "murcielago": TipoEnemigo("murcielago", "Murciélago", "debil", 4, (90, 235, 115), 10, 0.8),
    "lobo": TipoEnemigo("lobo", "Lobo", "medio", 8, (245, 205, 55), 25, 0.8),
    "bandido": TipoEnemigo("bandido", "Bandido", "medio", 8, (245, 145, 40), 25, 0.9),
    "ogro": TipoEnemigo("ogro", "Ogro", "fuerte", 12, (210, 65, 75), 50, 1.0),
    "guardian_final": TipoEnemigo(
        "guardian_final", "Guardián sombrío", "final_1",
        110, (85, 66, 130), 500, 0.45, 81,
    ),
    "cazador_final": TipoEnemigo(
        "cazador_final", "Cazador abisal", "final_2",
        130, (95, 55, 145), 650, 0.5, 88,
    ),
    "coloso_final": TipoEnemigo(
        "coloso_final", "Coloso del vacío", "final_3",
        170, (70, 50, 115), 850, 0.55, 95,
    ),
    "jefe_final": TipoEnemigo(
        "jefe_final", "Señor del castillo", "final_jefe",
        500, (90, 55, 145), 5000, 0.65, 100,
    ),
    "guardian_final_mundo8": TipoEnemigo(
        "guardian_final_mundo8", "Caballero del último umbral",
        "final_8_1", 190, (112, 89, 62), 1000, 0.6, 92,
    ),
    "cazador_final_mundo8": TipoEnemigo(
        "cazador_final_mundo8", "Vigía del último umbral",
        "final_8_2", 220, (129, 77, 60), 1250, 0.65, 96,
    ),
    "coloso_final_mundo8": TipoEnemigo(
        "coloso_final_mundo8", "Coloso del último umbral",
        "final_8_3", 260, (80, 72, 105), 1500, 0.7, 99,
    ),
    "jefe_mundo8": TipoEnemigo(
        "jefe_mundo8", "Guardián del Mundo Final", "final_jefe8",
        800, (106, 62, 92), 10000, 0.7, 100,
    ),
    "jefe_mision": TipoEnemigo(
        "jefe_mision", "Guardián de la región", "jefe_mision",
        45, (122, 91, 58), 250, 0.45, 25,
    ),
}


# Daño de cada golpe antes de aplicar la armadura.
DAÑO_POR_CATEGORIA = {
    "debil": 8, "medio": 13, "fuerte": 19, "jefe_mision": 22,
    "final_1": 30, "final_2": 34, "final_3": 38, "final_jefe": 45,
    "final_8_1": 34, "final_8_2": 38, "final_8_3": 42, "final_jefe8": 52,
}


# Algunas celdas de las hojas de sprites son paisaje, no criaturas. Para esos
# casos se elige a mano la imagen: (bioma, categoría) -> (hoja, fila, columna).
SPRITES_ELEGIDOS = {
    ("bosque", "medio"): ("07", 4, 4),        # lobo
    ("bosque", "fuerte"): ("07", 5, 4),       # monstruo de madera
    ("bosque", "jefe_mision"): ("07", 5, 2),  # criatura del bosque
    ("pantano", "fuerte"): ("02", 5, 3),      # planta carnívora
    ("nieve", "medio"): ("03", 5, 1),         # lobo
    ("nieve", "fuerte"): ("03", 4, 6),        # gólem de hielo
    ("nieve", "jefe_mision"): ("03", 4, 4),   # caballero de hielo
}


def _sprite_elegido(mundo_id, categoria, tamano):
    bioma = BIOMAS_POR_MUNDO.get(mundo_id)
    celda = SPRITES_ELEGIDOS.get((bioma, categoria))
    if celda is None:
        return None
    hoja, fila, columna = celda
    return cargar_sprite(
        f"biomas/{bioma}/enemigos/enemigo_hoja4_p{hoja}_r{fila}_c{columna:02}.png",
        ancho=tamano, alto=tamano,
        limpiar_tarjeta=True, categoria_sprite="enemigos",
    )


class Enemigo:
    _sprites = {}
    _archivos_sprite = {
        "debil": "enemy1.png",
        "medio": "enemy2.png",
        "fuerte": "wolf.png",
        "final_1": "enemigod.png",
        "final_2": "enemigod2.png",
        "final_3": "enemigod3.png",
        "final_jefe": "jefe finald.png",
        "final_8_1": "enemigod.png",
        "final_8_2": "enemigod2.png",
        "final_8_3": "enemigod3.png",
        "final_jefe8": "jefe finald.png",
        "jefe_mision": "wolf.png",
    }
    MULTIPLICADORES_MUNDO = {
        1: (1, 1),
        2: (2, 2),
        3: (2, 2),
        4: (3, 2),
        5: (3, 2),
        6: (4, 2),
        7: (1, 1),
        8: (1, 1),
    }

    def __init__(self, tipo_id, x, y, numero, mundo_id=1):
        self.tipo = TIPOS_ENEMIGOS[tipo_id]
        self.es_jefe_final = tipo_id in (
            "jefe_final", "jefe_mundo8", "jefe_mision",
        )
        self.activo = not self.es_jefe_final
        clave_sprite = (mundo_id, self.tipo.categoria)
        if clave_sprite not in self._sprites:
            tamano = (
                72 if self.es_jefe_final
                else 48 if self.tipo.categoria.startswith("final_")
                else 34
            )
            self._sprites[clave_sprite] = _sprite_elegido(
                mundo_id, self.tipo.categoria, tamano,
            ) or cargar_sprite_bioma(
                mundo_id, "enemigos", numero, ancho=tamano, alto=tamano,
            ) or cargar_sprite(
                self._archivos_sprite[self.tipo.categoria],
                ancho=tamano, alto=tamano,
            )
        self.sprite = self._sprites[clave_sprite]
        self.sprite_combate = (
            pygame.transform.scale(self.sprite, (32, 32))
            if self.sprite is not None else None
        )
        self.id = f"{tipo_id}_{numero}"
        self.x = x
        self.y = y
        self.origen = (x, y)
        self._direccion = (0, 0)
        self._tiempo_direccion = 0
        self.nivel = self.tipo.nivel
        multiplicador_vida, multiplicador_experiencia = self.MULTIPLICADORES_MUNDO.get(
            mundo_id, self.MULTIPLICADORES_MUNDO[6],
        )
        self.mundo_id = mundo_id
        self.vida_maxima = self.tipo.vida_maxima * multiplicador_vida
        self.vida = self.vida_maxima
        self._experiencia = self.tipo.experiencia * multiplicador_experiencia
        self.recompensa_objeto = None
        if self.es_jefe_final:
            from expansion_contenido import (
                RECOMPENSAS_JEFES_EQUIPO, crear_equipo,
            )

            nombre_recompensa = RECOMPENSAS_JEFES_EQUIPO.get(mundo_id)
            if nombre_recompensa:
                self.recompensa_objeto = crear_equipo(nombre_recompensa)
        self.derrotado = False
        self.recompensa_entregada = False
        self.dificultad_zona = None

    @property
    def nombre(self):
        return self.tipo.nombre

    @property
    def categoria(self):
        return self.tipo.categoria

    @property
    def experiencia(self):
        return self._experiencia

    @property
    def daño(self):
        # Los mundos 2 a 6 pegan un 10 % más fuerte cada uno.
        factor = 1 + 0.1 * (self.mundo_id - 1) if self.mundo_id <= 6 else 1
        return round(DAÑO_POR_CATEGORIA[self.categoria] * factor)

    @property
    def intervalo_ataque(self):
        return 1000 / self.tipo.ataques_por_segundo

    def recibir_daño(self, cantidad):
        if self.derrotado:
            return 0
        daño = max(0, int(cantidad))
        aplicado = min(daño, self.vida)
        self.vida -= aplicado
        if self.vida == 0:
            self.derrotado = True
        return aplicado

    def volver_al_origen(self):
        self.x, self.y = self.origen

    def mover(self, mapa, jugador, delta_ms, perseguir=True):
        """Patrulla cerca de su sitio y persigue al jugador si se acerca."""
        if self.derrotado or not self.activo or self.es_jefe_final:
            return
        dx, dy = jugador.x - self.x, jugador.y - self.y
        if perseguir and max(abs(dx), abs(dy)) <= TILE_SIZE * 4:
            paso = 2
            direccion = ((dx > 2) - (dx < -2), (dy > 2) - (dy < -2))
        else:
            paso = 1
            self._tiempo_direccion -= delta_ms
            if self._tiempo_direccion <= 0:
                self._tiempo_direccion = random.randint(600, 1800)
                self._direccion = random.choice(
                    ((0, 0), (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)),
                )
            direccion = self._direccion
        for eje in (0, 1):
            x = self.x + (direccion[0] * paso if eje == 0 else 0)
            y = self.y + (direccion[1] * paso if eje == 1 else 0)
            if (x, y) == (self.x, self.y):
                continue
            # Nunca se aleja más de tres casillas de donde apareció.
            if max(abs(x - self.origen[0]), abs(y - self.origen[1])) > TILE_SIZE * 3:
                continue
            caja = pygame.Rect(x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
            if mapa.colisiona_rect(caja) or any(
                not npc.oculto
                and caja.colliderect((npc.x, npc.y, TILE_SIZE, TILE_SIZE))
                for npc in mapa.npcs
            ):
                self._tiempo_direccion = 0
                continue
            self.x, self.y = x, y

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        if self.derrotado or not self.activo:
            return
        tamano = 24
        x = self.x + (TILE_SIZE - tamano) // 2 - cam_x
        y = self.y + (TILE_SIZE - tamano) // 2 - cam_y
        sprite = self._sprites.get((self.mundo_id, self.categoria))
        if sprite is None:
            pygame.draw.rect(ventana, (82, 80, 96), (x, y, tamano, tamano))
        else:
            ventana.blit(
                sprite,
                sprite.get_rect(
                    center=(self.x + TILE_SIZE // 2 - cam_x,
                            self.y + TILE_SIZE // 2 - cam_y),
                ),
            )
        ancho_barra = TILE_SIZE
        barra_x = self.x - cam_x
        barra_y = self.y - cam_y - 7
        pygame.draw.rect(ventana, (45, 35, 35), (barra_x, barra_y, ancho_barra, 4))
        pygame.draw.rect(
            ventana,
            (75, 220, 95),
            (barra_x, barra_y, ancho_barra * self.vida / self.vida_maxima, 4),
        )


class SistemaDificultad:
    ZONAS = (
        ("facil", 12),
        ("media", 24),
        ("dificil", 38),
        ("extrema", float("inf")),
    )

    def zona_para(self, tile_x, tile_y, inicio=(2, 2)):
        distancia = max(abs(tile_x - inicio[0]), abs(tile_y - inicio[1]))
        for zona, limite in self.ZONAS:
            if distancia <= limite:
                return zona
        return self.ZONAS[-1][0]


class GeneradorEnemigos:
    DISTRIBUCION = {
        "facil": ("babosa_verde", "murcielago", "babosa_verde"),
        "media": ("babosa_verde", "lobo", "bandido", "lobo"),
        "dificil": ("lobo", "bandido", "ogro"),
        "extrema": ("ogro", "ogro"),
    }

    def __init__(self, mapa, dificultad=None):
        self.mapa = mapa
        self.dificultad = dificultad or SistemaDificultad()

    def generar(self, inicio=(2, 2)):
        zonas = {}
        for y in range(1, self.mapa.alto - 1):
            for x in range(1, self.mapa.ancho - 1):
                if self.mapa.tiles[y][x] not in (0, 3):
                    continue
                zona = self.dificultad.zona_para(x, y, inicio)
                zonas.setdefault(zona, []).append((x, y))

        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.mapa.npcs
        }
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in self.mapa.objetos
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in getattr(self.mapa, "cofres", ())
        )
        ocupadas.update(
            (x, y)
            for y in range(max(1, inicio[1] - 3), min(self.mapa.alto - 1, inicio[1] + 4))
            for x in range(max(1, inicio[0] - 3), min(self.mapa.ancho - 1, inicio[0] + 4))
        )
        castillo = getattr(self.mapa, "castillo", None)
        if castillo is not None:
            zona_protegida = castillo.rect.inflate(TILE_SIZE * 2, TILE_SIZE * 2)
            ocupadas.update(
                (x, y)
                for y in range(
                    zona_protegida.top // TILE_SIZE,
                    (zona_protegida.bottom + TILE_SIZE - 1) // TILE_SIZE,
                )
                for x in range(
                    zona_protegida.left // TILE_SIZE,
                    (zona_protegida.right + TILE_SIZE - 1) // TILE_SIZE,
                )
            )
        for puerta in getattr(self.mapa, "puertas", ()):
            ocupadas.add((
                puerta.x // TILE_SIZE,
                puerta.y // TILE_SIZE,
            ))
        if not getattr(self.mapa, "puertas", ()) and getattr(self.mapa, "puerta", None) is not None:
            ocupadas.add((
                self.mapa.puerta.x // TILE_SIZE,
                self.mapa.puerta.y // TILE_SIZE,
            ))
        if getattr(self.mapa, "elemento_secreto", None) is not None:
            ocupadas.add((
                self.mapa.elemento_secreto.x // TILE_SIZE,
                self.mapa.elemento_secreto.y // TILE_SIZE,
            ))
        enemigos = []
        if getattr(self.mapa, "mundo_id", 1) in (7, 8):
            return self._generar_enemigos_finales(inicio)

        numero = 0
        for zona, tipos in self.DISTRIBUCION.items():
            casillas = zonas.get(zona, [])
            random.shuffle(casillas)
            elegidas = []
            for x, y in casillas:
                if (x, y) in ocupadas:
                    continue
                if any(max(abs(x - ox), abs(y - oy)) < 3 for ox, oy in ocupadas):
                    continue
                elegidas.append((x, y))
                ocupadas.add((x, y))
                if len(elegidas) == len(tipos):
                    break

            if len(elegidas) != len(tipos):
                raise RuntimeError(
                    f"No hay suficientes casillas libres para enemigos en zona {zona}."
                )
            for tipo_id, (x, y) in zip(tipos, elegidas):
                numero += 1
                enemigo = Enemigo(
                    tipo_id, x * TILE_SIZE, y * TILE_SIZE, numero,
                    mundo_id=getattr(self.mapa, "mundo_id", 1),
                )
                enemigo.dificultad_zona = zona
                enemigos.append(enemigo)
        return enemigos

    def _generar_enemigos_finales(self, inicio):
        mundo_id = self.mapa.mundo_id
        castillo = getattr(self.mapa, "castillo", None)
        if castillo is None:
            raise RuntimeError("El mundo final necesita su castillo central.")

        centro_x = castillo.rect.centerx // TILE_SIZE
        centro_y = castillo.rect.centery // TILE_SIZE
        zona_protegida = castillo.rect.inflate(TILE_SIZE * 2, TILE_SIZE * 2)
        ocupadas = {
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in getattr(self.mapa, "puertas", ())
        }
        ocupadas.update(
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.mapa.npcs
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.mapa.cofres
        )
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in self.mapa.objetos
        )
        ocupadas.update(
            (x, y)
            for y in range(max(1, inicio[1] - 4), min(self.mapa.alto - 1, inicio[1] + 5))
            for x in range(max(1, inicio[0] - 4), min(self.mapa.ancho - 1, inicio[0] + 5))
        )
        objetivos = (
            (-12, -8), (0, -14), (12, -8),
            (12, 8), (0, 14), (-12, 8),
        )
        tipos = (
            (
                "guardian_final", "cazador_final", "coloso_final",
                "guardian_final", "cazador_final", "coloso_final",
            )
            if mundo_id == 7 else
            (
                "guardian_final_mundo8", "cazador_final_mundo8",
                "coloso_final_mundo8", "guardian_final_mundo8",
                "cazador_final_mundo8", "coloso_final_mundo8",
            )
        )
        enemigos = []
        for indice, ((dx, dy), tipo_id) in enumerate(zip(objetivos, tipos), start=1):
            objetivo = (centro_x + dx, centro_y + dy)
            candidatos = sorted(
                (
                    (x, y)
                    for y in range(2, self.mapa.alto - 2)
                    for x in range(2, self.mapa.ancho - 2)
                    if self.mapa.tiles[y][x] in (0, 3)
                    and (x, y) not in ocupadas
                    and not zona_protegida.colliderect(
                        pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE),
                    )
                    and all(
                        max(abs(x - ox), abs(y - oy)) >= 4
                        for ox, oy in ocupadas
                    )
                ),
                key=lambda punto: (
                    abs(punto[0] - objetivo[0]) + abs(punto[1] - objetivo[1]),
                    abs(punto[0] - centro_x) + abs(punto[1] - centro_y),
                ),
            )
            if not candidatos:
                raise RuntimeError("No se pudieron ubicar los guardianes del mundo final.")
            x, y = candidatos[0]
            ocupadas.add((x, y))
            enemigo = Enemigo(
                tipo_id, x * TILE_SIZE, y * TILE_SIZE, indice,
                mundo_id=mundo_id,
            )
            enemigo.nivel = (
                81 + indice * 2 if mundo_id == 7 else 91 + indice * 2
            )
            enemigo.dificultad_zona = "final"
            enemigos.append(enemigo)

        objetivos_adicionales = (
            (20, 0), (14, 14), (0, 20), (-14, 14), (-20, 0),
            (-14, -14), (0, -20), (14, -14), (23, 9),
        )
        for indice, (dx, dy) in enumerate(objetivos_adicionales, start=7):
            objetivo = (centro_x + dx, centro_y + dy)
            tipo_id = tipos[(indice - 1) % len(tipos)]
            candidatos = sorted(
                (
                    (x, y)
                    for y in range(2, self.mapa.alto - 2)
                    for x in range(2, self.mapa.ancho - 2)
                    if self.mapa.tiles[y][x] in (0, 3)
                    and (x, y) not in ocupadas
                    and not zona_protegida.colliderect(
                        pygame.Rect(
                            x * TILE_SIZE, y * TILE_SIZE,
                            TILE_SIZE, TILE_SIZE,
                        ),
                    )
                    and all(
                        max(abs(x - ox), abs(y - oy)) >= 4
                        for ox, oy in ocupadas
                    )
                ),
                key=lambda punto: (
                    abs(punto[0] - objetivo[0])
                    + abs(punto[1] - objetivo[1]),
                    abs(punto[0] - centro_x)
                    + abs(punto[1] - centro_y),
                ),
            )
            if not candidatos:
                raise RuntimeError(
                    "No se pudieron ubicar todos los guardianes del mundo final."
                )
            x, y = candidatos[0]
            ocupadas.add((x, y))
            enemigo = Enemigo(
                tipo_id, x * TILE_SIZE, y * TILE_SIZE, indice,
                mundo_id=mundo_id,
            )
            enemigo.nivel = (
                81 + indice * 2 if mundo_id == 7 else 91 + indice * 2
            )
            enemigo.dificultad_zona = "final"
            enemigos.append(enemigo)

        jefe_x = centro_x
        jefe_y = centro_y + 2
        jefe = Enemigo(
            "jefe_final" if mundo_id == 7 else "jefe_mundo8",
            jefe_x * TILE_SIZE, jefe_y * TILE_SIZE, mundo_id,
            mundo_id=mundo_id,
        )
        jefe.nivel = 100 if mundo_id == 7 else 110
        jefe.dificultad_zona = "castillo"
        enemigos.append(jefe)
        castillo.jefe = jefe
        return enemigos
