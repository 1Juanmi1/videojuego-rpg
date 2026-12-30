from ajustesjuego import TILE_SIZE
from mapa import Mapa


class MundoManager:
    MUSICAS = {mundo_id: "Mundo.mp3" for mundo_id in range(1, 9)}
    MUNDOS_DE_PRUEBA = {7, 8}

    def __init__(self, music_manager):
        self.music_manager = music_manager
        self.mundos = {1: Mapa(mundo_id=1)}
        self.mundo_actual_id = 1
        self.posiciones = {}
        self.mundos_visitados = {1}
        self.mundos_desbloqueados = {1, 2, 3, 4, 5, 6}
        self.modo_prueba = False
        self._mapa_prueba = None
        self._mapas_prueba = {}
        self.music_manager.play(self.MUSICAS[1])

    def obtener(self, mundo_id, semilla=None):
        if mundo_id not in self.MUSICAS:
            raise ValueError(f"El mundo {mundo_id} no existe.")
        if mundo_id not in self.mundos:
            self.mundos[mundo_id] = Mapa(mundo_id=mundo_id, semilla=semilla)
        return self.mundos[mundo_id]

    @property
    def actual(self):
        if self.modo_prueba and self._mapa_prueba is not None:
            return self._mapa_prueba
        return self.obtener(self.mundo_actual_id)

    def transicionar(
        self, jugador, destino, puerta_origen=None, *,
        modo_prueba=False, semilla_destino=None,
    ):
        if destino not in self.MUSICAS or destino == self.mundo_actual_id:
            return False

        origen = self.mundo_actual_id
        salida = puerta_origen or self.actual.puerta
        if not self.modo_prueba:
            self.posiciones[origen] = self._posicion_segura_cerca(
                salida.x, salida.y, self.actual,
            )
        self.mundo_actual_id = destino
        self.modo_prueba = bool(
            modo_prueba and destino in self.MUNDOS_DE_PRUEBA
        )
        if self.modo_prueba:
            self._mapa_prueba = self._mapas_prueba.get(destino)
            if self._mapa_prueba is None:
                self._mapa_prueba = Mapa(
                    mundo_id=destino, semilla=semilla_destino,
                )
                self._mapas_prueba[destino] = self._mapa_prueba
            nuevo_mundo = self._mapa_prueba
        else:
            self._mapa_prueba = None
            nuevo_mundo = self.obtener(destino, semilla=semilla_destino)
        if not self.modo_prueba:
            self.mundos_visitados.add(destino)
        self.music_manager.play(self.MUSICAS[destino])

        if destino in self.posiciones and not self.modo_prueba:
            jugador.x, jugador.y = self.posiciones[destino]
        else:
            jugador.x, jugador.y = self._posicion_segura_cerca(
                nuevo_mundo.puerta.x, nuevo_mundo.puerta.y, nuevo_mundo,
            )
        jugador.spawn_x = jugador.x
        jugador.spawn_y = jugador.y
        return True

    @staticmethod
    def _posicion_segura_cerca(x, y, mapa):
        tile_x, tile_y = x // TILE_SIZE, y // TILE_SIZE
        ocupadas = {
            (npc.x // TILE_SIZE, npc.y // TILE_SIZE)
            for npc in mapa.npcs if npc.vivo
        }
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in getattr(mapa, "cofres", ()) if not cofre.abierto
        )
        for radio in range(2, 7):
            for dx, dy in (
                (radio, 0), (-radio, 0), (0, radio), (0, -radio),
                (radio, radio), (-radio, radio), (radio, -radio),
                (-radio, -radio),
            ):
                destino = (tile_x + dx, tile_y + dy)
                px, py = destino[0] * TILE_SIZE, destino[1] * TILE_SIZE
                caja = (
                    px + TILE_SIZE // 2,
                    py + TILE_SIZE // 2,
                )
                if destino in ocupadas or mapa.es_pared(*caja):
                    continue
                return px, py

        raise RuntimeError(
            f"No se encontró una casilla de entrada segura para el mundo {mapa.mundo_id}."
        )
