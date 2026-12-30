"""La roca misteriosa del primer mundo y su escena."""
import pygame
import math
from ajustesjuego import TILE_SIZE


class Roca:
    def _iniciar_cinematica_roca(self, acceso_cerrado=False):
        self.rock_cinematic_seen = True
        self.rock_fissure_revealed = True
        self._rock_cinematic_active = True
        self._rock_cinematic_elapsed_ms = 0
        self._rock_cinematic_access_closed = acceso_cerrado
        self._rock_cinematic_dialogue = ""
        self._rock_shake_x = 0
        self._rock_shake_y = 0
        self.mensajes.limpiar()
        self.music_manager.stop()

    def _actualizar_cinematica_roca(self, delta_ms):
        duracion = 15_000
        self._rock_cinematic_elapsed_ms += max(
            0, min(int(delta_ms), 100),
        )
        transcurrido = self._rock_cinematic_elapsed_ms
        lineas = (
            (1_500, "La roca permanece inmóvil."),
            (4_500, "Bajo el silencio, algo responde."),
            (8_000, "Una grieta luminosa corta la piedra."),
            (12_000, "La roca no dice qué hay al otro lado."),
        )
        self._rock_cinematic_dialogue = next(
            (
                texto for momento, texto in reversed(lineas)
                if transcurrido >= momento
            ),
            "",
        )
        pulsos = max(
            0.0,
            1 - abs(transcurrido - 4_000) / 1_000,
            1 - abs(transcurrido - 8_500) / 1_200,
        )
        if pulsos:
            intensidad = pulsos * 5
            self._rock_shake_x = round(
                math.sin(transcurrido * 0.055) * intensidad,
            )
            self._rock_shake_y = round(
                math.cos(transcurrido * 0.071) * intensidad,
            )
        else:
            self._rock_shake_x = 0
            self._rock_shake_y = 0

        if transcurrido >= duracion:
            self._rock_cinematic_active = False
            self._rock_shake_x = 0
            self._rock_shake_y = 0
            self.music_manager.play(self.mundos.MUSICAS[self.mapa.mundo_id])
            self.mensajes.agregar(
                "El acceso temporal al modo de prueba se cerró."
                if self._rock_cinematic_access_closed
                else "La roca vuelve a guardar silencio."
            )
            self._rock_cinematic_access_closed = False

    def _interactuar_roca(self):
        elemento = self.mapa.elemento_secreto
        acceso_cerrado = False
        if self.mapa.mundo_id == 1:
            elemento.interacciones = min(30, elemento.interacciones + 1)
            self.rock_interaction_count = min(
                30, self.rock_interaction_count + 1,
            )
        else:
            elemento.interacciones += 1
        frases_roca = (
            "La roca no responde.",
            "La roca sigue ahí.",
            "¿Acabas de hablar con una roca?",
            "La roca parece ligeramente ofendida.",
        )
        self.mensajes.agregar(
            frases_roca[
                (elemento.interacciones - 1) % len(frases_roca)
            ]
        )
        if self.mapa.mundo_id == 1 \
                and self.rock_interaction_count % 5 == 0 \
                and self.rock_interaction_count < 30:
            self.mensajes.agregar(
                f"Interacciones: {self.rock_interaction_count}/30"
            )
        if self.mapa.mundo_id == 1:
            self.sistema_misiones.registrar_evento(
                "piedra", self.mapa.mundo_id,
                evento_id=(
                    self.mapa.mundo_id, elemento.interacciones,
                ),
            )
        else:
            self.sistema_misiones.registrar_evento(
                "camino_secreto", self.mapa.mundo_id,
                evento_id=(
                    self.mapa.mundo_id, elemento.interacciones,
                ),
            )
        if self.mapa.mundo_id == 1 \
                and self.rock_interaction_count == 25 \
                and not self.rock_test_access_unlocked:
            self.rock_test_access_unlocked = True
            self.mensajes.agregar(
                "Modo de prueba disponible: cruza el portal junto a la roca. "
                "Se cerrará tras 5 interacciones más con ella."
            )
            self._crear_portal_prueba()
            self.guardar_partida(mostrar=False)
        elif self.mapa.mundo_id == 1 \
                and self.rock_interaction_count == 30 \
                and self.rock_test_access_unlocked:
            self.rock_test_access_unlocked = False
            self._test_portal = None
            self.mensajes.agregar(
                "El acceso temporal al modo de prueba se cerró."
            )
            acceso_cerrado = True
            self.guardar_partida(mostrar=False)
        self.sistema_misiones.registrar_evento(
            "secreto", self.mapa.mundo_id,
            evento_id=(
                self.mapa.mundo_id, elemento.interacciones,
            ),
            mensajes=self.mensajes,
        )
        if not elemento.recompensado:
            if elemento.interacciones >= 3:
                elemento.recompensado = True
                self.jugador.sistema_niveles.agregar_experiencia(
                    self.jugador, 15, self.mensajes,
                )
                self.mensajes.agregar(
                    "La piedra se rió. No preguntaste por qué. +15 EXP."
                )
            else:
                self.mensajes.agregar(
                    f"La piedra parece normal... ({elemento.interacciones}/3)"
                )
        else:
            self.mensajes.agregar(
                "La roca ya reveló todo lo que tenía."
                if self.mapa.mundo_id == 1
                else "La piedra guarda silencio."
            )
        self._actualizar_porcentaje()
        if self.mapa.mundo_id == 1 \
                and self.rock_interaction_count == 30 \
                and not self.rock_cinematic_seen:
            self._iniciar_cinematica_roca(acceso_cerrado)
            self.guardar_partida(mostrar=False)
        else:
            self.guardar_partida()

    def _jugador_cerca_roca(self):
        roca = self.mapa.elemento_secreto
        if roca is None:
            return False
        rect_jugador = pygame.Rect(
            self.jugador.x, self.jugador.y,
            self.jugador.ancho, self.jugador.alto,
        )
        return rect_jugador.inflate(TILE_SIZE, TILE_SIZE).colliderect(roca.rect)
