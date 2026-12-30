import pygame
import random
from ajustesjuego import TILE_SIZE
from npc import NPC
from objetos import Objeto
from misiones import Mision
from enemigos import Enemigo, GeneradorEnemigos, SistemaDificultad
from puertas import (
    CastilloFinal, CastilloMundo, ElementoSecreto, GeneradorCuracion, Puerta,
)
from recursos import (
    cargar_imagen, cargar_sprite, cargar_sprite_bioma,
    cargar_sprites_atlas_mundo,
)
from cofres import Cofre
from expansion_contenido import (
    ARMADURAS_NUEVAS, ARMAS_NUEVAS, COLECCIONABLES_POR_MUNDO,
    MISIONES_NUEVAS, RECOMPENSAS_MISIONES_EQUIPO,
    crear_armaduras_nuevas, crear_armas_nuevas, crear_equipo,
    crear_objetos_coleccion,
)
from marcadores_mision import MarcadorMision
from expansion_mundos import CONFIGS, crear_misiones


COLORES_BASE_BIOMA = {
    1: (59, 126, 46),
    2: (224, 184, 105),
    3: (91, 82, 57),
    4: (198, 226, 238),
    5: (59, 126, 46),
    6: (224, 184, 105),
    7: (70, 37, 91),
    8: (74, 74, 88),
}

COLORES_CAMINO_BIOMA = {
    1: (58, 98, 52),
    2: (179, 137, 85),
    3: (55, 68, 52),
    4: (160, 190, 207),
    5: (58, 98, 52),
    6: (179, 137, 85),
    7: (69, 23, 82),
    8: (48, 48, 60),
}

ARBOLES_POR_MUNDO = {
    1: (1, 3, 8, 9, 10, 12, 15, 19),
    2: (13, 14, 18),
    3: (9, 11, 12, 15),
    4: (5, 10, 16),
    5: (1, 3, 8, 9, 10, 12, 15, 19),
    6: (13, 14, 18),
    7: (4, 6, 7, 11),
    8: (1, 2, 4, 6, 19),
}

NOMBRES_MUNDOS = {
    1: "Bosque Esmeralda",
    2: "Desierto Dorado",
}

PLANTAS_POR_MUNDO = {
    1: (1, 3, 5, 7, 9, 10, 12, 13, 14, 15, 16, 17),
    2: (3, 5, 9, 14),
    3: (1, 3, 5, 7, 9, 10, 12, 14, 15, 16, 17),
    4: (5, 9, 14, 16),
    5: (1, 3, 5, 7, 9, 10, 12, 13, 14, 15, 16, 17),
    6: (3, 5, 9, 14),
    7: (4, 6, 7, 8, 10, 11, 12, 13, 16),
    8: (1, 2, 4, 6, 9, 12, 16),
}


class Mapa:
    def __init__(self, ancho=60, alto=60, mundo_id=1, semilla=None):
        self.ancho = ancho
        self.alto = alto
        self.mundo_id = mundo_id
        self.nombre = (
            CONFIGS[mundo_id].nombre if mundo_id in CONFIGS
            else NOMBRES_MUNDOS.get(mundo_id, f"Mundo {mundo_id}")
        )
        self.tiles = [[0 for _ in range(ancho)] for _ in range(alto)]
        self.npcs = []
        self.objetos = []
        self.cofres = []
        self.elementos_mision = []
        self.misiones = []
        self.house_anchors = []
        self.entidades_casa = {}
        self.castillo = None
        self.generador_curacion = None
        self._semilla = random.getrandbits(32) if semilla is None else int(semilla)
        estado_azar = random.getstate()
        random.seed(self._semilla)
        self.sistema_dificultad = SistemaDificultad()

        self.cargar_sprites()
        self.generar_paredes()
        self.generar_caminos()
        self.generar_lagos()
        if mundo_id == 3:
            self._generar_borde_isla()
            self._generar_rio_tropical()
        self.generar_bosques()
        self.generar_aldeas()
        if mundo_id == 6:
            self._crear_npc_oculto()
        for indice, npc in enumerate(self.npcs, start=1):
            npc.id = f"mundo_{self.mundo_id}_npc_{indice}"
            npc.aplicar_sprite_bioma(self.mundo_id, indice - 1)
        self._asignar_misiones_nuevas()
        self.generar_objetos_ocultos()
        for indice, objeto in enumerate(self.objetos, start=1):
            objeto.id = f"mundo_{self.mundo_id}_objeto_{indice}"
            objeto.mundo_id = self.mundo_id
            objeto.aplicar_sprite_bioma(self.mundo_id, indice - 1)
        self.generar_cofres()
        self._crear_cofre_coleccion()
        self._crear_cofre_oculto_mision()
        self.puertas = self._crear_puertas()
        self.puerta = self.puertas[0]
        self.generador_curacion = self._crear_generador_curacion()
        self.elemento_secreto = self._crear_elemento_secreto()
        self.enemigos = GeneradorEnemigos(
            self, self.sistema_dificultad,
        ).generar()
        self._crear_jefe_de_mision()
        self._crear_marcadores_mision()
        if self.mundo_id == 8 and self.castillo is not None:
            from objetos import crear_armadura_final

            jefe = self.castillo.jefe
            x = self.castillo.rect.centerx // TILE_SIZE
            y = self.castillo.rect.bottom // TILE_SIZE + 2
            caja = pygame.Rect(
                x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE,
            )
            if caja.colliderect(self.castillo.rect):
                x = self.castillo.rect.right // TILE_SIZE + 2
            cofre_final = Cofre(
                x * TILE_SIZE, y * TILE_SIZE, self.mundo_id, 999,
                "raro",
                semilla=self._semilla + 8999,
                contenido=(crear_armadura_final(),),
                oculto=True,
                cuenta_progreso=False,
            )
            cofre_final.id = "mundo_8_recompensa_jefe"
            cofre_final.bloqueado_por_jefe_id = jefe.id if jefe else None
            cofre_final.revelar_solo_jefe = True
            self.cofres.append(cofre_final)
        self._asignar_entidades_casas()
        for indice, npc in enumerate(self.npcs):
            if indice < len(self.cofres) and npc.rol != "bibliotecario":
                npc.dialogos.append(
                    f"Dicen que hay un cofre escondido por {self.nombre.lower()}."
                )
        if self.mundo_id in (2, 4, 6, 8):
            self._crear_bibliotecario()
        self._generar_vegetacion_ambiental()
        self._crear_indice_espacial()
        random.setstate(estado_azar)

    def cargar_sprites(self):
        def cargar(nombre, color):
            img = cargar_imagen(nombre)
            if img is None:
                surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
                surf.fill(color)
                return surf
            return pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))

        color_base = COLORES_BASE_BIOMA.get(self.mundo_id, (34, 139, 34))
        if self.mundo_id in (2, 6):
            self.img_cesped = cargar("path.png", color_base)
        elif self.mundo_id in (4, 7, 8):
            self.img_cesped = pygame.Surface((TILE_SIZE, TILE_SIZE))
            self.img_cesped.fill(color_base)
        else:
            self.img_cesped = cargar("grass.png", color_base)
            if self.mundo_id in CONFIGS:
                self.img_cesped.fill(
                    CONFIGS[self.mundo_id].color_cesped,
                    special_flags=pygame.BLEND_RGB_MULT,
                )
        self.img_pared = cargar("wall.png", (139,69,19))
        self.img_agua = cargar(
            "aguad.png" if self.mundo_id == 7 else "water.png",
            (42, 35, 76) if self.mundo_id == 7 else (0, 191, 255),
        )
        if self.mundo_id in (4, 8):
            self.img_camino = pygame.Surface((TILE_SIZE, TILE_SIZE))
            self.img_camino.fill(
                COLORES_CAMINO_BIOMA.get(self.mundo_id, color_base),
            )
        else:
            self.img_camino = cargar(
                "caminod.png" if self.mundo_id == 7 else "path.png",
                (110, 70, 135) if self.mundo_id == 7 else (210,180,140),
            )
        self.img_arbol = cargar(
            "arbold.png" if self.mundo_id == 7 else "tree.png",
            (92, 59, 114) if self.mundo_id == 7 else (0,100,0),
        )
        self.img_house = cargar("house.png", (150,75,0))
        self.img_lantern = cargar("lantern.png", (255,255,100))
        arboles_atlas = cargar_sprites_atlas_mundo(
            self.mundo_id, "arboles",
        )
        if arboles_atlas:
            self.sprites_arboles = self._escalar_sprites(
                arboles_atlas,
                round(TILE_SIZE * 1.6),
                round(TILE_SIZE * 2),
            )
        else:
            self.sprites_arboles = self._cargar_vegetacion(
                "arbol",
                ARBOLES_POR_MUNDO.get(
                    self.mundo_id, ARBOLES_POR_MUNDO[1],
                ),
                round(TILE_SIZE * 1.6),
                round(TILE_SIZE * 2),
            )
        if not self.sprites_arboles:
            columna_arbol = 2 if self.mundo_id == 7 else 3
            arbol = cargar_sprite_bioma(
                self.mundo_id, "terreno",
                prefijo=f"terreno_hoja3_r3_c0{columna_arbol}",
                ancho=round(TILE_SIZE * 1.25),
                alto=round(TILE_SIZE * 1.7),
                limpiar_tarjeta=True,
            )
            if arbol is None:
                arbol = cargar_sprite(
                    "arbold.png" if self.mundo_id == 7 else "tree.png",
                    ancho=round(TILE_SIZE * 1.25),
                    alto=round(TILE_SIZE * 1.7),
                ) or self.img_arbol
            self.sprites_arboles = [arbol]
        self.img_arbol_sprite = self.sprites_arboles[0]
        self.sprites_plantas = self._cargar_vegetacion(
            "planta",
            PLANTAS_POR_MUNDO.get(self.mundo_id, PLANTAS_POR_MUNDO[1]),
            round(TILE_SIZE * 0.9),
            round(TILE_SIZE * 0.9),
        )
        self.sprites_detalle_suelo = self._cargar_vegetacion(
            "detalle_suelo", (1, 2, 3, 4),
            round(TILE_SIZE * 1.5), round(TILE_SIZE * 0.9),
        )
        casas_atlas = cargar_sprites_atlas_mundo(
            self.mundo_id, "casas",
        )
        if casas_atlas:
            self.sprites_casas_originales = casas_atlas
        else:
            self.img_house_original = cargar_sprite_bioma(
                self.mundo_id, "casas", prefijo="casa_hoja3_",
                ancho=TILE_SIZE * 4, alto=TILE_SIZE * 4,
            )
            if self.img_house_original is None:
                self.img_house_original = cargar_sprite(
                    "house.png", ancho=TILE_SIZE * 4, alto=TILE_SIZE * 4,
                ) or self.img_house.copy()
            self.sprites_casas_originales = (self.img_house_original,)
        self.img_house_original = self.sprites_casas_originales[0]
        self._escalar_casas()
        self.img_cristal = cargar_sprite(
            "cristald.png", ancho=TILE_SIZE, alto=TILE_SIZE,
        )

    @staticmethod
    def _escalar_sprites(sprites, max_ancho, max_alto):
        escalados = []
        for sprite in sprites:
            factor = min(
                max_ancho / sprite.get_width(),
                max_alto / sprite.get_height(),
            )
            dimensiones = (
                max(1, round(sprite.get_width() * factor)),
                max(1, round(sprite.get_height() * factor)),
            )
            escalados.append(
                pygame.transform.scale(sprite, dimensiones)
                if dimensiones != sprite.get_size() else sprite
            )
        return escalados

    def _escalar_casas(self):
        self.sprites_casas_grandes = self._escalar_sprites(
            self.sprites_casas_originales,
            TILE_SIZE * 4,
            TILE_SIZE * 4,
        )
        self.img_casa_grande = self.sprites_casas_grandes[0]

    @staticmethod
    def _cargar_vegetacion(categoria, variantes, ancho, alto):
        sprites = []
        for variante in variantes:
            ruta = (
                f"biomas/_vegetacion_medieval/"
                f"{categoria}_{variante:02}.png"
            )
            imagen = cargar_imagen(ruta)
            if imagen is None:
                continue
            factor = min(ancho / imagen.get_width(), alto / imagen.get_height())
            dimensiones = (
                max(1, round(imagen.get_width() * factor)),
                max(1, round(imagen.get_height() * factor)),
            )
            sprites.append(
                pygame.transform.scale(imagen, dimensiones)
                if dimensiones != imagen.get_size() else imagen
            )
        return sprites

    def _generar_vegetacion_ambiental(self):
        self.vegetacion_ambiental = []
        if not self.sprites_plantas:
            return

        rng = random.Random(self._semilla ^ 0x5EED)
        candidatos = []
        for y in range(1, self.alto - 1):
            for x in range(1, self.ancho - 1):
                if self.tiles[y][x] != 0:
                    continue
                if any(
                    abs(x - centro_x) <= 7 and abs(y - centro_y) <= 7
                    for centro_x, centro_y in self.centros_aldeas
                ):
                    continue
                if any(
                    self.tiles[y + dy][x + dx] != 0
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                    if dx or dy
                ):
                    continue
                candidatos.append((x, y))

        rng.shuffle(candidatos)
        cantidad = min(36, max(8, round(self.ancho * self.alto * 0.008)))
        elegidas = []
        for x, y in candidatos:
            if any(
                abs(x - ex) < 2 and abs(y - ey) < 2
                for ex, ey in elegidas
            ):
                continue
            sprite = rng.choice(self.sprites_plantas)
            self.vegetacion_ambiental.append((x, y, sprite))
            elegidas.append((x, y))
            if len(elegidas) >= cantidad:
                break

        if self.mundo_id in (1, 3, 5) and self.sprites_detalle_suelo:
            detalles = 0
            for x, y in candidatos:
                if any(
                    abs(x - ex) < 3 and abs(y - ey) < 3
                    for ex, ey in elegidas
                ):
                    continue
                sprite = rng.choice(self.sprites_detalle_suelo)
                self.vegetacion_ambiental.append((x, y, sprite))
                detalles += 1
                if detalles == 2:
                    break

    def generar_paredes(self):
        # bordes cerrados para evitar huecos raros
        for i in range(self.ancho):
            self.tiles[0][i] = 1
            self.tiles[self.alto-1][i] = 1
        for j in range(self.alto):
            self.tiles[j][0] = 1
            self.tiles[j][self.ancho-1] = 1

    def generar_caminos(self):
        for y in range(20, self.alto-10, 20):
            for x in range(1, self.ancho - 1):
                self.tiles[y][x] = 3
        for x in range(20, self.ancho-10, 20):
            for y in range(1, self.alto - 1):
                self.tiles[y][x] = 3

    def generar_lagos(self):
        cantidad = CONFIGS[self.mundo_id].cantidad_agua if self.mundo_id in CONFIGS else (
            6 if self.mundo_id == 2 else 3
        )
        centros = (
            (self.ancho // 5, self.alto // 5),
            (4 * self.ancho // 5, 4 * self.alto // 5),
        )
        lagos_generados = 0
        intentos = 0
        while lagos_generados < cantidad and intentos < cantidad * 20:
            intentos += 1
            cx = random.randint(6, self.ancho - 7)
            cy = random.randint(6, self.alto - 7)
            if any(max(abs(cx - ax), abs(cy - ay)) < 9 for ax, ay in centros):
                continue
            rx, ry = random.randint(2, 4), random.randint(2, 4)
            umbral = random.uniform(0.9, 1.18)
            superficie = []
            for y in range(cy - ry, cy + ry + 1):
                for x in range(cx - rx, cx + rx + 1):
                    if not (1 <= x < self.ancho - 1 and 1 <= y < self.alto - 1):
                        continue
                    elipse = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                    if elipse > umbral:
                        continue
                    if self.tiles[y][x] != 0:
                        continue
                    if any(
                        self.tiles[ny][nx] == 3
                        for ny in range(max(1, y - 1), min(self.alto - 1, y + 2))
                        for nx in range(max(1, x - 1), min(self.ancho - 1, x + 2))
                    ):
                        continue
                    superficie.append((x, y))
            if len(superficie) < 5:
                continue
            for x, y in superficie:
                self.tiles[y][x] = 2
            lagos_generados += 1

    def _generar_borde_isla(self):
        for y in (1, 2):
            for x in range(1, self.ancho - 1):
                if self.tiles[y][x] == 0:
                    self.tiles[y][x] = 2
                if self.tiles[self.alto - 1 - y][x] == 0:
                    self.tiles[self.alto - 1 - y][x] = 2
        for x in (1, 2):
            for y in range(1, self.alto - 1):
                if self.tiles[y][x] == 0:
                    self.tiles[y][x] = 2
                if self.tiles[y][self.ancho - 1 - x] == 0:
                    self.tiles[y][self.ancho - 1 - x] = 2

    def _generar_rio_tropical(self):
        y = self.alto // 2
        limite_minimo = max(3, y - 7)
        limite_maximo = min(self.alto - 4, y + 7)
        for x in range(2, self.ancho - 2):
            siguiente_y = max(
                limite_minimo,
                min(limite_maximo, y + random.choice((-1, 0, 0, 1))),
            )
            for river_y in range(min(y, siguiente_y), max(y, siguiente_y) + 1):
                for river_x in (x, x + 1):
                    if self.tiles[river_y][river_x] == 0:
                        self.tiles[river_y][river_x] = 2
            y = siguiente_y

    def generar_bosques(self):
        densidad = (
            CONFIGS[self.mundo_id].densidad_arboles
            if self.mundo_id in CONFIGS else 0.12
        )
        self.centros_aldeas = [
            (self.ancho // 5, self.alto // 5),
            (4 * self.ancho // 5, 4 * self.alto // 5),
        ]
        filas, columnas = 3, 3
        for fila in range(filas):
            for columna in range(columnas):
                cx = round((columna + 0.5) * self.ancho / columnas)
                cy = round((fila + 0.5) * self.alto / filas)
                if any(abs(cx - vx) <= 8 and abs(cy - vy) <= 8 for vx, vy in self.centros_aldeas):
                    continue
                intentos = 90 if self.mundo_id == 2 else 65
                for _ in range(intentos):
                    tx = cx + random.randint(-5, 5)
                    ty = cy + random.randint(-5, 5)
                    if not (1 <= tx < self.ancho - 1 and 1 <= ty < self.alto - 1):
                        continue
                    if self.tiles[ty][tx] != 0 or random.random() >= densidad:
                        continue
                    if any(
                        0 <= ty + dy < self.alto
                        and 0 <= tx + dx < self.ancho
                        and self.tiles[ty + dy][tx + dx] == 3
                        for dy in range(-2, 3)
                        for dx in range(-2, 3)
                    ):
                        continue
                    vecinos = sum(
                        1
                        for dy in range(-1, 2)
                        for dx in range(-1, 2)
                        if (dx or dy)
                        and 0 <= ty + dy < self.alto
                        and 0 <= tx + dx < self.ancho
                        and self.tiles[ty + dy][tx + dx] == 4
                    )
                    if vecinos <= 2:
                        self.tiles[ty][tx] = 4
        if self.mundo_id == 7:
            centro = (self.ancho // 2, self.alto // 2)
            agregados = 0
            for _ in range(self.ancho * self.alto):
                if agregados >= 42:
                    break
                tx = random.randint(2, self.ancho - 3)
                ty = random.randint(2, self.alto - 3)
                if self.tiles[ty][tx] != 0:
                    continue
                if max(abs(tx - centro[0]), abs(ty - centro[1])) < 11:
                    continue
                self.tiles[ty][tx] = 7
                agregados += 1

    def generar_aldeas(self):
        if self.mundo_id in (7, 8):
            centro_x, centro_y = self.ancho // 2, self.alto // 2
            self.centros_aldeas = []
            radio = 9 if self.mundo_id == 7 else 11
            for y in range(max(1, centro_y - radio), min(self.alto - 1, centro_y + radio + 1)):
                for x in range(max(1, centro_x - radio), min(self.ancho - 1, centro_x + radio + 1)):
                    self.tiles[y][x] = 0
            ancho_castillo = 12 if self.mundo_id == 7 else 14
            alto_castillo = 12 if self.mundo_id == 7 else 14
            self.castillo = CastilloFinal(
                (centro_x - ancho_castillo // 2) * TILE_SIZE,
                (centro_y - alto_castillo // 2) * TILE_SIZE,
                TILE_SIZE * ancho_castillo,
                TILE_SIZE * alto_castillo,
            )
            npc = NPC(
                7 * TILE_SIZE, 4 * TILE_SIZE,
                "Cronista de la Distorsión" if self.mundo_id == 7
                else "Cronista del Castillo",
                ["He reunido encargos para quien se atreva a explorar."],
                genero="femenino",
            )
            npc.mundo_id = self.mundo_id
            self.npcs.append(npc)
            return

        if self.mundo_id >= 3:
            self._generar_asentamiento_expandido()
            self._crear_castillo_mundo()
            return

        encargos = [
            ("Granjero", "masculino", "Necesito semillas para mi campo.", "Semillas", "Consigue semillas para el campo."),
            ("Mercadera", "femenino", "Se me perdió una sandalia en el camino.", "Sandalia", "Trae una sandalia perdida."),
            ("Anciano", "masculino", "Busco un libro viejo del bosque.", "Libro viejo", "Encuentra el libro viejo."),
            ("Exploradora", "femenino", "¿Podrías traerme una flor?", "Flor", "Encuentra una flor silvestre."),
            ("Cantero", "masculino", "Necesito una piedra brillante.", "Piedra brillante", "Encuentra una piedra brillante."),
            ("Herbolaria", "femenino", "Me hacen falta hierbas curativas.", "Hierbas", "Recolecta hierbas curativas."),
        ]
        self.centros_aldeas = [
            (self.ancho // 5, self.alto // 5),
            (4 * self.ancho // 5, 4 * self.alto // 5),
        ]
        ubicaciones_objetos = set()
        encargos_pendientes = []
        mision_caceria_asignada = False

        for centro_x, centro_y in self.centros_aldeas:
            for y in range(max(1, centro_y - 6), min(self.alto - 1, centro_y + 7)):
                for x in range(max(1, centro_x - 6), min(self.ancho - 1, centro_x + 7)):
                    if self.tiles[y][x] in (2, 4):
                        self.tiles[y][x] = 0

            casas = [
                (centro_x - 5, centro_y - 5),
                (centro_x + 1, centro_y - 5),
                (centro_x - 5, centro_y + 1),
                (centro_x + 1, centro_y + 1),
            ]
            for casa_x, casa_y in casas:
                if (
                    casa_x < 1 or casa_y < 1
                    or casa_x + 3 >= self.ancho - 1
                    or casa_y + 3 >= self.alto - 1
                ):
                    continue
                if any(
                    self.tiles[y][x] == 3
                    for y in range(max(1, casa_y - 1), min(self.alto - 1, casa_y + 5))
                    for x in range(max(1, casa_x - 1), min(self.ancho - 1, casa_x + 5))
                ):
                    continue
                self.house_anchors.append((casa_x, casa_y))
                for y in range(casa_y, casa_y + 4):
                    for x in range(casa_x, casa_x + 4):
                        self.tiles[y][x] = 5

            zona_castillo = (
                self.castillo.rect.inflate(TILE_SIZE * 2, TILE_SIZE * 2)
                if self.castillo else None
            )
            posiciones_npc = [
                (x, y)
                for y in range(max(1, centro_y - 8), min(self.alto - 1, centro_y + 9))
                for x in range(max(1, centro_x - 8), min(self.ancho - 1, centro_x + 9))
                if self.tiles[y][x] == 0
                and not (
                    zona_castillo
                    and zona_castillo.collidepoint(
                        x * TILE_SIZE + TILE_SIZE // 2,
                        y * TILE_SIZE + TILE_SIZE // 2,
                    )
                )
            ]
            random.shuffle(posiciones_npc)
            ocupadas = set()
            for x, y in posiciones_npc:
                if len(ocupadas) == 8:
                    break
                if any(max(abs(x - ox), abs(y - oy)) < 2 for ox, oy in ocupadas):
                    continue
                ocupadas.add((x, y))
                ubicaciones_objetos.add((x, y))

                if self.mundo_id == 1 and len(ocupadas) <= len(encargos):
                    nombre, genero, dialogo, nombre_objeto, descripcion = encargos[len(ocupadas) - 1]
                    mision = Mision(
                        nombre,
                        descripcion,
                        objeto_requerido=nombre_objeto,
                        id=f"{centro_x}_{centro_y}_{nombre}",
                        recompensa_experiencia=20,
                    )
                    npc = NPC(
                        x * TILE_SIZE, y * TILE_SIZE, nombre, [dialogo],
                        genero=genero, mision=mision,
                    )
                    self.npcs.append(npc)
                    encargos_pendientes.append((mision, nombre_objeto, npc))
                else:
                    tipo, genero = random.choice([
                        ("Aldeano", "masculino"),
                        ("Viajera", "femenino"),
                        ("Artesana", "femenino"),
                        ("Pastor", "masculino"),
                    ])
                    mision = None
                    if self.mundo_id == 1 and not mision_caceria_asignada:
                        mision = Mision(
                            "Control de amenazas",
                            "Derrota a 3 enemigos débiles.",
                            id="caza_enemigos_debiles",
                            dificultad="media",
                            objetivo_tipo="enemigo",
                            objetivo_enemigo="debil",
                            required_progress=3,
                            recompensa_experiencia=50,
                        )
                        mision_caceria_asignada = True
                    self.npcs.append(NPC(
                        x * TILE_SIZE, y * TILE_SIZE, tipo,
                        ["Hola, viajero.", "Qué buen día para explorar."],
                        genero=genero, mision=mision,
                    ))

        for mision, nombre_objeto, npc in encargos_pendientes:
            casilla_objeto = self._buscar_objeto_mision(npc, ubicaciones_objetos)
            if casilla_objeto is not None:
                ox, oy = casilla_objeto
                objeto = Objeto(
                    -1, -1, nombre_objeto, "mision",
                    mision=mision,
                )
                cofre = self._crear_cofre_objeto(
                    ox, oy, objeto, mision=mision,
                    id_cofre=f"mundo_{self.mundo_id}_encargo_{mision.id}",
                )
                self.cofres.append(cofre)
                ubicaciones_objetos.add(casilla_objeto)

        for npc in self.npcs:
            npc.mundo_id = self.mundo_id
        self._crear_castillo_mundo()

    def _crear_npc_oculto(self):
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.npcs
        }
        ocupadas.update(
            (casa_x + dx, casa_y + dy)
            for casa_x, casa_y in self.house_anchors
            for dx in range(4) for dy in range(4)
        )
        x, y = self._buscar_posicion_libre((self.ancho - 10, 8), ocupadas)
        npc = NPC(
            x * TILE_SIZE, y * TILE_SIZE, "Guardián del Árbol",
            ["Encontraste mi escondite. La arboleda guarda más secretos."],
            genero="masculino",
        )
        npc.mundo_id = self.mundo_id
        npc.oculto = True
        npc.rol = "npc_oculto"
        self.npcs.append(npc)

    def _crear_bibliotecario(self):
        ocupadas = {
            (entidad.x // TILE_SIZE, entidad.y // TILE_SIZE)
            for entidad in (
                *self.npcs, *self.objetos, *self.cofres, *self.puertas,
                *self.enemigos, *self.elementos_mision,
            )
        }
        ocupadas.update(
            (x, y)
            for casa_x, casa_y in self.house_anchors
            for y in range(casa_y, casa_y + 4)
            for x in range(casa_x, casa_x + 4)
        )
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        centros = getattr(self, "centros_aldeas", ())
        centro = (
            centros[(self.mundo_id // 2) % len(centros)]
            if centros else (self.ancho // 2, self.alto // 2 + 12)
        )
        x, y = self._buscar_posicion_libre(centro, ocupadas)
        npc = NPC(
            x * TILE_SIZE, y * TILE_SIZE, "Bibliotecario",
            ["No todavía."], genero="masculino",
        )
        npc.id = f"mundo_{self.mundo_id}_bibliotecario"
        npc.mundo_id = self.mundo_id
        npc.rol = "bibliotecario"
        npc.aplicar_sprite_bioma(self.mundo_id, len(self.npcs))
        self.npcs.append(npc)

    def _asignar_misiones_nuevas(self):
        from misiones import Mision

        mercader = next(
            (
                npc for npc in self.npcs
                if "mercad" in npc.nombre.lower()
            ),
            None,
        )
        if self.mundo_id in (2, 3):
            if mercader is None:
                mercader = self.npcs[0]
                mercader.nombre = (
                    "Mercader del desierto" if self.mundo_id == 2
                    else "Mercader del pantano"
                )
            mercader.rol = "mercader"
        npc_oculto = next(
            (npc for npc in self.npcs if npc.rol == "npc_oculto"),
            None,
        )
        entradas = [
            (numero, nombre, tipo, objetivo, cantidad, xp, descripcion)
            for numero, (mundo, nombre, tipo, objetivo, cantidad, xp, descripcion)
            in enumerate(MISIONES_NUEVAS, start=1)
            if mundo == self.mundo_id
        ]
        if not entradas or not self.npcs:
            return
        for indice, (
            numero, nombre, tipo, objetivo, cantidad, xp, descripcion,
        ) in enumerate(entradas):
            npc = (
                mercader if objetivo == "mercader" and mercader
                else npc_oculto if objetivo == "npc_oculto" and npc_oculto
                else self.npcs[indice % len(self.npcs)]
            )
            objetivo_objeto = objetivo if tipo == "recolectar" else None
            objetivo_evento = (
                objetivo
                if tipo in (
                    "hablar", "comercio", "anomalia",
                    "objeto_distorsionado", "pieza",
                )
                else None
            )
            recompensa_objeto = None
            if numero == 1:
                from objetos import Objeto

                recompensa_objeto = Objeto(
                    -1, -1, "Semilla antigua", "recurso",
                    archivo_sprite="berries.png", quantity=1,
                    descripcion="Una semilla adicional como recompensa.",
                )
            elif numero == 9:
                from objetos import Objeto

                recompensa_objeto = Objeto(
                    -1, -1, "Fragmentos de experiencia", "recurso",
                    archivo_sprite="cristald.png", quantity=1,
                    descripcion="Fragmentos encontrados dentro del cofre.",
                    recompensa_experiencia=10,
                )
            recompensas_objeto = tuple(
                crear_equipo(nombre)
                for nombre in RECOMPENSAS_MISIONES_EQUIPO.get(
                    f"expansion_M{numero:03d}", (),
                )
            )
            mision = Mision(
                nombre, descripcion,
                id=f"expansion_M{numero:03d}",
                dificultad=(
                    "dificil" if xp >= 80
                    else "media" if xp >= 45 else "facil"
                ),
                objetivo_tipo=tipo,
                objetivo_enemigo=(
                    objetivo if tipo == "enemigo" else None
                ),
                objetivo_objeto=objetivo_objeto,
                objetivo_evento=objetivo_evento,
                required_progress=cantidad,
                recompensa_experiencia=xp,
                recompensa_objeto=recompensa_objeto,
                recompensas_objeto=recompensas_objeto,
                mundo_id=self.mundo_id,
                es_secreta=False,
            )
            mision.npc_id = npc.id
            npc.misiones.append(mision)
            if npc.mision is None:
                npc.mision = mision

    def _crear_cofre_coleccion(self):
        contenido = crear_objetos_coleccion(self.mundo_id)
        armas = crear_armas_nuevas()
        armaduras = crear_armaduras_nuevas()
        if self.mundo_id <= len(armas):
            contenido.append(armas[self.mundo_id - 1])
        if self.mundo_id <= len(armaduras):
            contenido.append(armaduras[self.mundo_id - 1])
        if self.mundo_id == 8 and len(armaduras) > 8:
            contenido.append(armaduras[-1])
        if self.mundo_id <= 6:
            from objetos import Objeto

            madera = 15 if self.mundo_id == 6 else (
                10 if self.mundo_id == 1 else 8
            )
            contenido.append(Objeto(
                -1, -1, "Madera", "recurso", archivo_sprite="wood.png",
                quantity=madera,
                descripcion="Madera reunida para los encargos de la región.",
            ))
            if self.mundo_id == 1:
                contenido.append(Objeto(
                    -1, -1, "Bayas curativas", "curativo",
                    archivo_sprite="berries.png", healing=3, quantity=3,
                    descripcion="Comida para el mercader hambriento.",
                ))
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(self.house_anchors)
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        casilla = self._buscar_casilla_objeto(ocupadas)
        if casilla is None:
            raise RuntimeError(
                f"No hay ubicación para la colección del mundo {self.mundo_id}."
            )
        x, y = casilla
        cofre = Cofre(
            x * TILE_SIZE, y * TILE_SIZE, self.mundo_id, 800,
            "epico", semilla=self._semilla + self.mundo_id * 10000 + 800,
            contenido=contenido, cuenta_progreso=False,
        )
        cofre.id = f"mundo_{self.mundo_id}_coleccion"
        self.cofres.append(cofre)

    def _crear_cofre_oculto_mision(self):
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(self.house_anchors)
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        casilla = self._buscar_casilla_objeto(ocupadas)
        if casilla is None:
            raise RuntimeError(
                f"No hay ubicación para el cofre secreto del mundo {self.mundo_id}."
            )
        x, y = casilla
        nombre = "Gallina escondida" if self.mundo_id == 1 else (
            COLECCIONABLES_POR_MUNDO[self.mundo_id][0][0]
        )
        from objetos import Objeto

        recompensa = Objeto(
            -1, -1, nombre, "mision",
            archivo_sprite="npc.png" if self.mundo_id == 1 else "cofred.png",
            quantity=1, descripcion="Hallazgo oculto de esta región.",
        )
        contenido = [recompensa]
        cofre = Cofre(
            x * TILE_SIZE, y * TILE_SIZE, self.mundo_id, 801,
            "raro", semilla=self._semilla + self.mundo_id * 10000 + 801,
            contenido=tuple(contenido), oculto=True, cuenta_progreso=False,
        )
        cofre.id = f"mundo_{self.mundo_id}_cofre_secreto_mision"
        cofre.es_cofre_oculto = True
        self.cofres.append(cofre)

    def _crear_jefe_de_mision(self):
        if self.mundo_id not in (2, 3, 4, 5, 6):
            return
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(
            (enemigo.x // TILE_SIZE, enemigo.y // TILE_SIZE)
            for enemigo in self.enemigos
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in self.puertas
        )
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        x, y = self._buscar_posicion_libre(
            (self.ancho // 2, self.alto // 2 + 10), ocupadas,
        )
        jefe = Enemigo(
            "jefe_mision", x * TILE_SIZE, y * TILE_SIZE, self.mundo_id,
            mundo_id=self.mundo_id,
        )
        jefe.activo = True
        jefe.dificultad_zona = "jefe"
        self.enemigos.append(jefe)

    def _crear_marcadores_mision(self):
        cantidad_por_tipo = {
            3: {"burbujas": 10},
            5: {"pieza": 1},
            7: {"anomalia": 5, "objeto_distorsionado": 5},
        }.get(self.mundo_id, {})
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(
            (enemigo.x // TILE_SIZE, enemigo.y // TILE_SIZE)
            for enemigo in self.enemigos
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in self.puertas
        )
        for tipo, cantidad in cantidad_por_tipo.items():
            for numero in range(1, cantidad + 1):
                x, y = self._buscar_posicion_libre(
                    (
                        8 + (numero * 7) % max(1, self.ancho - 16),
                        8 + (numero * 11) % max(1, self.alto - 16),
                    ),
                    ocupadas,
                )
                marcador = MarcadorMision(
                    x * TILE_SIZE, y * TILE_SIZE,
                    self.mundo_id, tipo, numero,
                )
                self.elementos_mision.append(marcador)
                ocupadas.add((x, y))

    def _crear_castillo_mundo(self):
        if self.mundo_id not in range(1, 7):
            return
        ancho, alto = 10, 10
        candidatos = [
            (x, y)
            for x in range(
                max(2, self.ancho - ancho - 12),
                self.ancho - ancho - 1,
            )
            for y in range(2, self.alto - alto - 1)
            if not any(
                pygame.Rect(
                    x * TILE_SIZE, y * TILE_SIZE,
                    ancho * TILE_SIZE, alto * TILE_SIZE,
                ).inflate(TILE_SIZE * 2, TILE_SIZE * 2).colliderect(
                    pygame.Rect(
                        npc.x, npc.y, TILE_SIZE, TILE_SIZE,
                    ),
                )
                for npc in self.npcs
            )
            and not any(
                pygame.Rect(
                    casa_x * TILE_SIZE, casa_y * TILE_SIZE,
                    TILE_SIZE * 4, TILE_SIZE * 4,
                ).inflate(TILE_SIZE * 2, TILE_SIZE * 2).colliderect(
                    pygame.Rect(
                        x * TILE_SIZE, y * TILE_SIZE,
                        ancho * TILE_SIZE, alto * TILE_SIZE,
                    ),
                )
                for casa_x, casa_y in self.house_anchors
            )
            and not any(
                pygame.Rect(
                    x * TILE_SIZE, y * TILE_SIZE,
                    ancho * TILE_SIZE, alto * TILE_SIZE,
                ).inflate(TILE_SIZE * 2, TILE_SIZE * 2).colliderect(
                    pygame.Rect(cofre.x, cofre.y, TILE_SIZE, TILE_SIZE),
                )
                for cofre in self.cofres
            )
        ]
        if not candidatos:
            raise RuntimeError(
                f"No se encontró un lugar para el castillo del mundo {self.mundo_id}."
            )
        x, y = min(
            candidatos,
            key=lambda punto: (
                abs(punto[1] + alto // 2 - self.alto // 2)
                + abs(punto[0] + ancho // 2 - (self.ancho - 8)),
                random.random(),
            ),
        )
        for tile_y in range(y, y + alto):
            for tile_x in range(x, x + ancho):
                self.tiles[tile_y][tile_x] = 0
        entrada_x = x + ancho // 2
        for tile_y in range(y + alto, min(self.alto - 1, y + alto + 5)):
            self.tiles[tile_y][entrada_x] = 3
        self.castillo = CastilloMundo(
            x * TILE_SIZE, y * TILE_SIZE,
            ancho * TILE_SIZE, alto * TILE_SIZE,
        )

    def _asignar_entidades_casas(self):
        entidades_npc = set()
        entidades_cofre = set()
        for casa_x, casa_y in self.house_anchors:
            centro_x, centro_y = casa_x + 2, casa_y + 2
            npc = min(
                (
                    candidato for candidato in self.npcs
                    if candidato not in entidades_npc
                    and not candidato.oculto
                ),
                key=lambda candidato: (
                    abs(candidato.x // TILE_SIZE - centro_x)
                    + abs(candidato.y // TILE_SIZE - centro_y)
                ),
                default=None,
            )
            cofre = min(
                (
                    candidato for candidato in self.cofres
                    if candidato not in entidades_cofre
                    and not candidato.oculto
                    and candidato.mision is None
                    and candidato.cuenta_progreso
                ),
                key=lambda candidato: (
                    abs(candidato.x // TILE_SIZE - centro_x)
                    + abs(candidato.y // TILE_SIZE - centro_y)
                ),
                default=None,
            )
            if npc is None and cofre is None:
                continue
            self.entidades_casa[(casa_x, casa_y)] = {
                "npc": npc,
                "cofre": cofre,
            }
            if npc is not None:
                entidades_npc.add(npc)
                npc.oculto = True
            if cofre is not None:
                entidades_cofre.add(cofre)
                cofre.oculto = True

    def _generar_asentamiento_expandido(self):
        configuracion = CONFIGS[self.mundo_id]
        self.centros_aldeas = [
            (self.ancho // 4, self.alto // 4),
            (3 * self.ancho // 4, 3 * self.alto // 4),
        ]
        entradas_mision = crear_misiones(self.mundo_id)
        self.misiones = [
            Mision(
                entrada["nombre"], entrada["descripcion"],
                id=entrada["id"],
                objeto_requerido=entrada["objeto_requerido"],
                objetivo_tipo=entrada["objetivo_tipo"],
                objetivo_enemigo=entrada["objetivo_enemigo"],
                required_progress=entrada["required_progress"],
                recompensa_experiencia=entrada["recompensa_experiencia"],
                mundo_id=self.mundo_id,
            )
            for entrada in entradas_mision
        ]

        ocupadas = set()
        for indice, (nombre, genero, dialogo) in enumerate(configuracion.npc):
            centro = self.centros_aldeas[indice // 4]
            zona_castillo = (
                self.castillo.rect.inflate(TILE_SIZE * 2, TILE_SIZE * 2)
                if self.castillo else None
            )
            candidatos = [
                (x, y)
                for y in range(max(2, centro[1] - 9), min(self.alto - 2, centro[1] + 10))
                for x in range(max(2, centro[0] - 9), min(self.ancho - 2, centro[0] + 10))
                if self.tiles[y][x] == 0
                and (x, y) not in ocupadas
                and all(max(abs(x - ox), abs(y - oy)) >= 2 for ox, oy in ocupadas)
            ]
            if not candidatos:
                raise RuntimeError(
                    f"No hay ubicación para el NPC {nombre} del mundo {self.mundo_id}."
                )
            x, y = random.choice(candidatos)
            ocupadas.add((x, y))
            misiones_npc = [
                mision for entrada, mision in zip(
                    entradas_mision, self.misiones,
                )
                if entrada["npc_indice"] == indice
            ]
            npc = NPC(
                x * TILE_SIZE, y * TILE_SIZE, nombre, [dialogo],
                genero=genero, mision=misiones_npc[0] if misiones_npc else None,
            )
            npc.asignar_misiones(misiones_npc, self.mundo_id)
            self.npcs.append(npc)

        self._generar_casas_expandido()
        if self.mundo_id in (4, 6):
            self._generar_formaciones_de_paredes(configuracion.densidad_paredes)

    def _generar_casas_expandido(self):
        for centro_x, centro_y in self.centros_aldeas:
            candidatos = [
                (x, y)
                for y in range(max(1, centro_y - 10), min(self.alto - 4, centro_y + 11))
                for x in range(max(1, centro_x - 10), min(self.ancho - 4, centro_x + 11))
                if all(
                    self.tiles[ty][tx] == 0
                    for ty in range(y, y + 4)
                    for tx in range(x, x + 4)
                )
                and not any(
                    self.tiles[ty][tx] == 3
                    for ty in range(max(1, y - 1), min(self.alto - 1, y + 5))
                    for tx in range(max(1, x - 1), min(self.ancho - 1, x + 5))
                )
                and not any(
                    abs(npc.x // TILE_SIZE - (x + 2)) < 4
                    and abs(npc.y // TILE_SIZE - (y + 2)) < 4
                    for npc in self.npcs
                )
                and all(
                    max(abs(x - hx), abs(y - hy)) >= 5
                    for hx, hy in self.house_anchors
                )
            ]
            candidatos.sort(
                key=lambda punto: (
                    abs(punto[0] + 2 - centro_x)
                    + abs(punto[1] + 2 - centro_y)
                    + random.random() * 4
                ),
            )
            casas_generadas = 0
            for casa_x, casa_y in candidatos:
                if any(
                    max(abs(casa_x - hx), abs(casa_y - hy)) < 5
                    for hx, hy in self.house_anchors
                ):
                    continue
                self.house_anchors.append((casa_x, casa_y))
                for y in range(casa_y, casa_y + 4):
                    for x in range(casa_x, casa_x + 4):
                        self.tiles[y][x] = 5
                casas_generadas += 1
                if casas_generadas == 2:
                    break

    def _generar_formaciones_de_paredes(self, densidad):
        intentos = round(self.ancho * self.alto * densidad / 12)
        centros = getattr(self, "centros_aldeas", ())
        ocupados = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        for _ in range(intentos):
            x = random.randint(2, self.ancho - 3)
            y = random.randint(2, self.alto - 3)
            if self.tiles[y][x] != 0 or (x, y) in ocupados:
                continue
            if any(max(abs(x - ax), abs(y - ay)) < 8 for ax, ay in centros):
                continue
            self.tiles[y][x] = 1

    def generar_cofres(self):
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE) for npc in self.npcs
        }
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in self.objetos
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(self.house_anchors)
        candidatos = [
            (x, y)
            for y in range(2, self.alto - 2)
            for x in range(2, self.ancho - 2)
            if self.tiles[y][x] == 0
            and not (
                self.castillo
                and self.castillo.rect.inflate(
                    TILE_SIZE * 2, TILE_SIZE * 2,
                ).collidepoint(
                    x * TILE_SIZE + TILE_SIZE // 2,
                    y * TILE_SIZE + TILE_SIZE // 2,
                )
            )
            and all(max(abs(x - ox), abs(y - oy)) >= 3 for ox, oy in ocupadas)
        ]
        random.shuffle(candidatos)
        cantidad = 3 if self.mundo_id in (1, 2) else 5
        colocados = []
        for x, y in candidatos:
            if any(max(abs(x - ox), abs(y - oy)) < 6 for ox, oy in colocados):
                continue
            indice = len(colocados)
            numero = 1 + sum(
                cofre.cuenta_progreso for cofre in self.cofres
            ) + indice
            rareza = (
                "raro" if indice == cantidad - 1
                else "poco_comun" if indice == 0 else "comun"
            )
            self.cofres.append(Cofre(
                x * TILE_SIZE, y * TILE_SIZE, self.mundo_id, numero,
                rareza, semilla=self._semilla + self.mundo_id * 100 + indice,
            ))
            colocados.append((x, y))
            if len(colocados) >= cantidad:
                break
        if len(colocados) < cantidad:
            raise RuntimeError(f"No se pudieron ubicar cofres en el mundo {self.mundo_id}.")

    def generar_objetos_ocultos(self):
        if self.mundo_id >= 3:
            return
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.npcs
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in self.objetos
        )
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        botin = (
            (
                "Hacha escondida", 2, 1.5,
                "Un arma ligera encontrada tras unos arbustos.",
                "wood.png",
            ),
            ("Poción pequeña", 0, 0, "Recupera 3 HP.", "berries.png"),
            ("Bomba", 0, 0, "Una bomba escondida.", None),
        ) if self.mundo_id == 1 else (
            ("Espada del eco", 4, 2.5, "Una espada del segundo mundo.", "wood.png"),
            ("Poción mediana", 0, 0, "Recupera 6 HP.", "berries.png"),
            ("Bomba fuerte", 0, 0, "Una bomba reforzada.", None),
        )
        for indice, (nombre, damage, velocidad, descripcion, sprite) in enumerate(botin):
            casilla = self._buscar_casilla_objeto(ocupadas)
            if casilla is None:
                continue
            x, y = casilla
            es_arma = velocidad > 0
            objeto = Objeto(
                -1, -1, nombre,
                "arma" if es_arma else ("bomba" if "Bomba" in nombre else "curativo"),
                archivo_sprite=sprite,
                damage=damage,
                healing=0 if es_arma or "Bomba" in nombre else (6 if "mediana" in nombre else 3),
                attacks_per_second=velocidad,
                quantity=1 if es_arma else 2,
                descripcion=descripcion,
                oculto=True,
                recompensa_experiencia=10 if indice == 0 and self.mundo_id == 1 else 0,
            )
            self.cofres.append(
                self._crear_cofre_objeto(
                    x, y, objeto, oculto=True, indice=indice,
                ),
            )
            ocupadas.add(casilla)

    def _crear_cofre_objeto(
        self, x, y, objeto, *, mision=None, oculto=False,
        indice=0, id_cofre=None,
    ):
        numero = 100 + indice + sum(
            cofre.id.startswith(f"mundo_{self.mundo_id}_objeto_")
            for cofre in self.cofres
        )
        cofre = Cofre(
            x * TILE_SIZE, y * TILE_SIZE, self.mundo_id, numero,
            "comun", semilla=self._semilla + self.mundo_id * 1000 + numero,
            contenido=(objeto,), oculto=oculto, cuenta_progreso=False,
        )
        if id_cofre:
            cofre.id = id_cofre
        elif not mision:
            cofre.id = f"mundo_{self.mundo_id}_objeto_{numero}"
        cofre.mision = mision
        return cofre

    def _buscar_objeto_mision(self, npc, ocupadas):
        nx, ny = npc.x // TILE_SIZE, npc.y // TILE_SIZE
        candidatos = []
        for y in range(max(2, ny - 7), min(self.alto - 2, ny + 8)):
            for x in range(max(2, nx - 7), min(self.ancho - 2, nx + 8)):
                distancia_npc = max(abs(x - nx), abs(y - ny))
                if not 2 <= distancia_npc <= 7 or self.tiles[y][x] != 0:
                    continue
                if max(abs(x - 2), abs(y - 2)) < 4:
                    continue
                if any(max(abs(x - ox), abs(y - oy)) < 2 for ox, oy in ocupadas):
                    continue
                candidatos.append((x, y))
        if not candidatos:
            return None
        distancia_preferida = random.randint(3, 6)
        cercanos = [
            casilla for casilla in candidatos
            if abs(max(abs(casilla[0] - nx), abs(casilla[1] - ny)) - distancia_preferida) <= 1
        ]
        return random.choice(cercanos or candidatos)

    def _buscar_posicion_libre(self, centro, ocupadas=()):
        cx, cy = centro
        candidatos = sorted(
            (
                (x, y)
                for y in range(1, self.alto - 1)
                for x in range(1, self.ancho - 1)
                if self.tiles[y][x] in (0, 3)
                and (x, y) not in ocupadas
            ),
            key=lambda punto: abs(punto[0] - cx) + abs(punto[1] - cy),
        )
        for x, y in candidatos:
            if all(max(abs(x - ox), abs(y - oy)) >= 2 for ox, oy in ocupadas):
                return x, y
        raise RuntimeError("No se encontró una casilla libre para la puerta.")

    def _crear_puertas(self):
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.npcs
        }
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in self.objetos
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE,
                    self.castillo.rect.bottom // TILE_SIZE,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE,
                    self.castillo.rect.right // TILE_SIZE,
                )
            )
        ocupadas.update(
            (enemigo.x // TILE_SIZE, enemigo.y // TILE_SIZE)
            for enemigo in getattr(self, "enemigos", ())
        )
        destinos = range(2, 7) if self.mundo_id == 1 else (
            (7,) if self.mundo_id == 8 else (1,)
        )
        puertas = []
        for destino in destinos:
            centro = (
                (self.ancho // 2 + (destino - 4) * 3, self.alto // 2)
                if self.mundo_id == 1 else
                (self.ancho - 4, self.alto - 4)
            )
            x, y = self._buscar_posicion_libre(centro, ocupadas)
            nombre = (
                CONFIGS[destino].nombre if destino in CONFIGS
                else NOMBRES_MUNDOS.get(destino, f"Mundo {destino}")
            )
            puertas.append(Puerta(x * TILE_SIZE, y * TILE_SIZE, destino, nombre))
            ocupadas.add((x, y))
        return puertas

    def _crear_elemento_secreto(self):
        if self.mundo_id in (7, 8):
            return None
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.npcs
        }
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in self.puertas
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        ocupadas.update(
            (enemigo.x // TILE_SIZE, enemigo.y // TILE_SIZE)
            for enemigo in getattr(self, "enemigos", ())
        )
        x, y = self._buscar_posicion_libre(
            (self.ancho // 2 + 2, self.alto // 2), ocupadas,
        )
        return ElementoSecreto(x * TILE_SIZE, y * TILE_SIZE)

    def _crear_generador_curacion(self):
        if self.mundo_id not in (7, 8):
            return None
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in self.npcs
        }
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in self.puertas
        )
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in self.cofres
        )
        if self.castillo is not None:
            ocupadas.update(
                (x, y)
                for y in range(
                    self.castillo.rect.top // TILE_SIZE - 1,
                    self.castillo.rect.bottom // TILE_SIZE + 1,
                )
                for x in range(
                    self.castillo.rect.left // TILE_SIZE - 1,
                    self.castillo.rect.right // TILE_SIZE + 1,
                )
            )
        x, y = self._buscar_posicion_libre(
            (
                self.ancho - 14 if self.mundo_id == 7 else self.ancho // 2 + 2,
                self.alto - 14 if self.mundo_id == 7 else self.alto // 2,
            ),
            ocupadas,
        )
        return GeneradorCuracion(x * TILE_SIZE, y * TILE_SIZE)

    def _buscar_casilla_objeto(self, ocupadas):
        for _ in range(300):
            x = random.randint(2, self.ancho - 3)
            y = random.randint(2, self.alto - 3)
            distancia_inicio = max(abs(x - 2), abs(y - 2))
            cerca_de_algo = any(
                max(abs(x - ox), abs(y - oy)) < 3
                for ox, oy in ocupadas
            )
            if (
                self.tiles[y][x] in (0, 3)
                and distancia_inicio >= 4
                and not cerca_de_algo
            ):
                return x, y
        return None

    def es_pared(self, x, y):
        tile_x = x // TILE_SIZE
        tile_y = y // TILE_SIZE
        if tile_x < 0 or tile_y < 0 or tile_x >= self.ancho or tile_y >= self.alto:
            return True
        return self.tiles[tile_y][tile_x] in (1, 2, 4, 5, 6, 7)

    def _crear_indice_espacial(self):
        self._entidades_por_casilla = {}
        for entidad in (*self.npcs, *self.objetos, *self.cofres):
            casilla = (entidad.x // TILE_SIZE, entidad.y // TILE_SIZE)
            self._entidades_por_casilla.setdefault(casilla, []).append(entidad)

    def entidades_cercanas(self, x, y, radio=2):
        tile_x, tile_y = x // TILE_SIZE, y // TILE_SIZE
        return (
            entidad
            for cy in range(max(0, tile_y - radio), min(self.alto, tile_y + radio + 1))
            for cx in range(max(0, tile_x - radio), min(self.ancho, tile_x + radio + 1))
            for entidad in self._entidades_por_casilla.get((cx, cy), ())
        )

    def colisiona_rect(self, rect):
        inicio_x = rect.left // TILE_SIZE
        fin_x = (rect.right - 1) // TILE_SIZE
        inicio_y = rect.top // TILE_SIZE
        fin_y = (rect.bottom - 1) // TILE_SIZE
        for tile_y in range(inicio_y, fin_y + 1):
            for tile_x in range(inicio_x, fin_x + 1):
                if self.es_pared(
                    tile_x * TILE_SIZE + TILE_SIZE // 2,
                    tile_y * TILE_SIZE + TILE_SIZE // 2,
                ):
                    return True
        if self.castillo is not None and self.castillo.colisiona_rect(rect):
            return True
        if (
            self.generador_curacion is not None
            and rect.colliderect(self.generador_curacion.rect)
        ):
            return True
        if any(
            not cofre.abierto and not cofre.oculto
            and rect.colliderect(
                pygame.Rect(cofre.x + 3, cofre.y + 5, TILE_SIZE - 6, TILE_SIZE - 8),
            )
            for cofre in self.cofres
        ):
            return True
        return False

    def actualizar_estado_castillo(self, force_unlocked=False):
        if self.castillo is None:
            return False
        guardianes = [
            enemigo for enemigo in self.enemigos
            if not enemigo.es_jefe_final
        ]
        if force_unlocked or (
            guardianes and all(enemigo.derrotado for enemigo in guardianes)
        ):
            self.castillo.desbloquear()
        return bool(self.castillo.jefe and self.castillo.jefe.derrotado)

    def dibujar(self, ventana, cam_x, cam_y, ancho_pantalla, alto_pantalla):
        start_x = max(0, cam_x // TILE_SIZE - 1)
        start_y = max(0, cam_y // TILE_SIZE - 1)
        end_x = min(self.ancho, (cam_x + ancho_pantalla) // TILE_SIZE + 1)
        end_y = min(self.alto, (cam_y + alto_pantalla) // TILE_SIZE + 1)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                rect = pygame.Rect(x*TILE_SIZE - cam_x, y*TILE_SIZE - cam_y, TILE_SIZE, TILE_SIZE)
                tile = self.tiles[y][x]
                ventana.blit(self.img_cesped, rect)
                if tile == 1:
                    ventana.blit(self.img_pared, rect)
                elif tile == 2:
                    ventana.blit(self.img_agua, rect)
                    color_espuma = (130, 214, 224)
                    if y == 0 or self.tiles[y - 1][x] != 2:
                        pygame.draw.line(
                            ventana, color_espuma,
                            (rect.left + 5, rect.top + 3),
                            (rect.right - 5, rect.top + 3), 2,
                        )
                    if y == self.alto - 1 or self.tiles[y + 1][x] != 2:
                        pygame.draw.line(
                            ventana, color_espuma,
                            (rect.left + 5, rect.bottom - 3),
                            (rect.right - 5, rect.bottom - 3), 2,
                        )
                    if x == 0 or self.tiles[y][x - 1] != 2:
                        pygame.draw.line(
                            ventana, color_espuma,
                            (rect.left + 3, rect.top + 5),
                            (rect.left + 3, rect.bottom - 5), 2,
                        )
                    if x == self.ancho - 1 or self.tiles[y][x + 1] != 2:
                        pygame.draw.line(
                            ventana, color_espuma,
                            (rect.right - 3, rect.top + 5),
                            (rect.right - 3, rect.bottom - 5), 2,
                        )
                elif tile == 3:
                    ventana.blit(self.img_camino, rect)
                elif tile == 4:
                    arbol = self.sprites_arboles[
                        (
                            (x // 10) * 73856093
                            ^ (y // 10) * 19349663
                            ^ self._semilla
                        ) % len(self.sprites_arboles)
                    ]
                    ventana.blit(
                        arbol,
                        (
                            rect.x + (TILE_SIZE - arbol.get_width()) // 2,
                            rect.bottom - arbol.get_height(),
                        ),
                    )
                elif tile == 7 and self.img_cristal is not None:
                    ventana.blit(self.img_cristal, rect)
                elif tile == 6:
                    ventana.blit(self.img_lantern, rect)
        for x, y, sprite in self.vegetacion_ambiental:
            px = x * TILE_SIZE - cam_x
            py = (y + 1) * TILE_SIZE - cam_y - sprite.get_height()
            if (
                px + sprite.get_width() < 0
                or py + sprite.get_height() < 0
                or px >= ancho_pantalla
                or py >= alto_pantalla
            ):
                continue
            ventana.blit(sprite, (px, py))
        for indice, (casa_x, casa_y) in enumerate(self.house_anchors):
            casa = self.sprites_casas_grandes[
                indice % len(self.sprites_casas_grandes)
            ]
            x = casa_x * TILE_SIZE - cam_x
            y = casa_y * TILE_SIZE - cam_y
            ventana.blit(
                casa,
                (
                    x + (TILE_SIZE * 4 - casa.get_width()) // 2,
                    y,
                ),
            )
        if self.castillo is not None:
            self.castillo.dibujar(ventana, cam_x, cam_y)
        if self.generador_curacion is not None:
            self.generador_curacion.dibujar(ventana, cam_x, cam_y)
        for cofre in self.cofres:
            cofre.dibujar(ventana, cam_x, cam_y)
