from collections import deque
import random

import pygame

from ajustesjuego import TILE_SIZE
from recursos import cargar_sprite


class NinoCompanero:
    FRASES = (
        "Creo que los árboles saben demasiado.",
        "Hoy vi un pez que parecía martes.",
        "¿Crees que las piedras tienen nombres?",
        "Tengo la sensación de que esa casa me está mirando.",
        "¿Por qué los enemigos nunca pagan impuestos?",
        "Creo que olvidé algo... pero no sé qué.",
    )
    PISTAS = (
        "Hmm... creo que hay algo por aquí.",
        "¿No viste eso?",
        "Creo que deberíamos revisar ese lugar.",
    )
    FRASES_DESAPARICION = (
        "¿Desaparecí? No. ¿Ya viste ese árbol?",
        "Yo siempre estuve aquí. Oye, ¿tienes hambre?",
        "¿Me buscabas? Mejor cuéntame qué íbamos a hacer.",
    )

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.sigue = True
        self.velocidad = 95
        self._fuente = pygame.font.SysFont("Arial", 13)
        self.sprite = cargar_sprite("child.png", ancho=36, alto=36)
        if self.sprite is None:
            self.sprite = pygame.Surface(
                (TILE_SIZE - 6, TILE_SIZE - 6), pygame.SRCALPHA,
            )
            pygame.draw.circle(
                self.sprite, (90, 96, 114), (self.sprite.get_width() // 2, 11), 7,
            )
            pygame.draw.rect(
                self.sprite, (90, 96, 114),
                (8, 17, self.sprite.get_width() - 16, 15), border_radius=5,
            )
        self._camino = []
        self._proxima_busqueda = 0
        self._proximo_dialogo = pygame.time.get_ticks() + random.randint(35000, 55000)
        self._proxima_pista = 0
        self.mensaje = ""
        self._mensaje_hasta = 0
        self.desaparecido = False
        self.desapariciones = 0
        self._desaparecido_hasta = 0
        self._proxima_desaparicion = pygame.time.get_ticks() + random.randint(
            90_000, 180_000,
        )

    def _buscar_camino(self, mapa, objetivo):
        inicio = (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
        obstaculos = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in mapa.npcs if npc.vivo
        }
        obstaculos.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in mapa.objetos if not objeto.recogido and not objeto.oculto
        )
        obstaculos.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa.cofres if not cofre.abierto and not cofre.oculto
        )
        limites = (
            max(0, min(inicio[0], objetivo[0]) - 12),
            min(mapa.ancho - 1, max(inicio[0], objetivo[0]) + 12),
            max(0, min(inicio[1], objetivo[1]) - 12),
            min(mapa.alto - 1, max(inicio[1], objetivo[1]) + 12),
        )
        cola = deque([inicio])
        anteriores = {inicio: None}
        while cola:
            actual = cola.popleft()
            if max(abs(actual[0] - objetivo[0]), abs(actual[1] - objetivo[1])) <= 1:
                objetivo = actual
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                vecino = (actual[0] + dx, actual[1] + dy)
                if vecino in anteriores:
                    continue
                if not (
                    limites[0] <= vecino[0] <= limites[1]
                    and limites[2] <= vecino[1] <= limites[3]
                ):
                    continue
                if vecino in obstaculos:
                    continue
                caja = pygame.Rect(
                    vecino[0] * TILE_SIZE + 3,
                    vecino[1] * TILE_SIZE + 3,
                    TILE_SIZE - 6,
                    TILE_SIZE - 6,
                )
                if mapa.colisiona_rect(caja):
                    continue
                anteriores[vecino] = actual
                cola.append(vecino)
        if objetivo not in anteriores:
            self._camino = []
            return
        camino = []
        while objetivo != inicio:
            camino.append(objetivo)
            objetivo = anteriores[objetivo]
        self._camino = list(reversed(camino))

    def _mover(self, dx, dy, mapa):
        nx = self.x + dx
        ny = self.y + dy
        caja = pygame.Rect(round(nx), round(ny), TILE_SIZE - 6, TILE_SIZE - 6)
        if mapa.colisiona_rect(caja):
            return False
        if any(
            npc.vivo and caja.colliderect(
                pygame.Rect(npc.x, npc.y, TILE_SIZE, TILE_SIZE),
            )
            for npc in mapa.npcs
        ):
            return False
        if any(
            not objeto.oculto and not objeto.recogido and caja.colliderect(
                pygame.Rect(
                    objeto.x, objeto.y,
                    objeto.sprite.get_width(), objeto.sprite.get_height(),
                ),
            )
            for objeto in mapa.objetos
        ):
            return False
        self.x = nx
        self.y = ny
        return True

    def actualizar(self, mapa, jugador, delta_segundos, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if self.desaparecido:
            if ahora < self._desaparecido_hasta:
                return None
            self.desaparecido = False
            self._desaparecido_hasta = 0
            self._camino.clear()
            self._proxima_busqueda = 0
            self._mostrar(
                self.FRASES_DESAPARICION[
                    (self.desapariciones - 1) % len(self.FRASES_DESAPARICION)
                ],
                ahora, 4500,
            )
            self._proxima_desaparicion = ahora + random.randint(
                180_000, 300_000,
            )
            return "regreso"

        if ahora >= self._proxima_desaparicion:
            self.desaparecido = True
            self.desapariciones += 1
            self._desaparecido_hasta = ahora + random.randint(5000, 9000)
            self._camino.clear()
            self.mensaje = ""
            self._mensaje_hasta = 0
            return "desaparicion"

        if self.sigue:
            destino = (int(jugador.x // TILE_SIZE), int(jugador.y // TILE_SIZE))
            companero_tile = (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
            distancia = pygame.Vector2(
                self.x - jugador.x, self.y - jugador.y,
            ).length()
            if distancia > TILE_SIZE * 1.5:
                if ahora >= self._proxima_busqueda or not self._camino:
                    self._buscar_camino(mapa, destino)
                    self._proxima_busqueda = ahora + 400
                if self._camino:
                    punto = pygame.Vector2(
                        self._camino[0][0] * TILE_SIZE + TILE_SIZE / 2,
                        self._camino[0][1] * TILE_SIZE + TILE_SIZE / 2,
                    )
                    actual = pygame.Vector2(self.x + TILE_SIZE / 2, self.y + TILE_SIZE / 2)
                    delta = punto - actual
                    if delta.length() < 5:
                        self._camino.pop(0)
                    elif delta.length_squared():
                        paso = delta.normalize() * min(self.velocidad * delta_segundos, delta.length())
                        if self._mover(paso.x, paso.y, mapa):
                            if int(self.x // TILE_SIZE) != companero_tile[0] or int(self.y // TILE_SIZE) != companero_tile[1]:
                                self._proxima_busqueda = 0
                        else:
                            self._camino = []
                            self._proxima_busqueda = 0
            else:
                self._camino.clear()

        if ahora >= self._proximo_dialogo:
            self._mostrar(random.choice(self.FRASES), ahora, 4000)
            self._proximo_dialogo = ahora + random.randint(45000, 80000)

    def reaccionar_a_oculto(self, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if ahora < self._proxima_pista:
            return
        self._mostrar(random.choice(self.PISTAS), ahora, 3200)
        self._proxima_pista = ahora + 12000

    def _mostrar(self, mensaje, ahora, duracion):
        self.mensaje = mensaje
        self._mensaje_hasta = ahora + duracion

    def quedarse(self):
        self.sigue = not self.sigue
        if not self.sigue:
            self._camino.clear()
        return self.sigue

    def reposicionar(self, mapa, x, y):
        centro_x, centro_y = round(x), round(y)
        for radio in range(5):
            for dx, dy in (
                (0, 0), (radio, 0), (-radio, 0), (0, radio), (0, -radio),
                (radio, radio), (-radio, radio), (radio, -radio), (-radio, -radio),
            ):
                px = centro_x + dx * TILE_SIZE
                py = centro_y + dy * TILE_SIZE
                if not mapa.es_pared(px + TILE_SIZE // 2, py + TILE_SIZE // 2):
                    self.x = float(px)
                    self.y = float(py)
                    self._camino.clear()
                    self._proxima_busqueda = 0
                    return

    def serializar_desaparicion(self, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        return {
            "desaparecido": self.desaparecido,
            "desapariciones": self.desapariciones,
            "regreso_restante_ms": max(
                0, self._desaparecido_hasta - ahora,
            ) if self.desaparecido else 0,
            "proxima_desaparicion_ms": max(
                0, self._proxima_desaparicion - ahora,
            ),
        }

    def restaurar_desaparicion(self, estado, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        self.desapariciones = max(0, int(estado.get("desapariciones", 0)))
        restante = max(0, int(estado.get("regreso_restante_ms", 0)))
        self.desaparecido = (
            estado.get("desaparecido", False) is True and restante > 0
        )
        self._desaparecido_hasta = (
            ahora + restante if self.desaparecido else 0
        )
        self._proxima_desaparicion = ahora + max(
            10_000, int(estado.get("proxima_desaparicion_ms", 120_000)),
        )

    def dibujar(self, ventana, cam_x=0, cam_y=0, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if self.desaparecido:
            return
        rect = pygame.Rect(round(self.x - cam_x), round(self.y - cam_y), TILE_SIZE - 6, TILE_SIZE - 6)
        ventana.blit(
            self.sprite,
            self.sprite.get_rect(center=rect.center),
        )
        if ahora < self._mensaje_hasta:
            texto = self._fuente.render(self.mensaje, True, (255, 255, 255))
            globo = texto.get_rect(midbottom=(rect.centerx, rect.top - 6)).inflate(12, 8)
            pygame.draw.rect(ventana, (22, 25, 34), globo, border_radius=6)
            pygame.draw.rect(ventana, (240, 195, 95), globo, 1, border_radius=6)
            ventana.blit(texto, texto.get_rect(center=globo.center))
