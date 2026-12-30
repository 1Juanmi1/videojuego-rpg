import pygame
import logging
from batallas import Batalla
from escena_interiores import Interiores
from escena_progreso import Progreso
from escena_prueba import ModoPrueba
from escena_roca import Roca
from personaje import Personaje
from hud import HUD
from ajustesjuego import TILE_SIZE
from mensajes import Mensajes
from pausa import MenuPausa
from misiones import SistemaMisiones
from companero import NinoCompanero
from musica import MusicManager
from sistemas_exploracion import EventoAbsurdo, SistemaObjetosOcultos
from mundos import MundoManager
from guardado import GestorGuardado

class EscenarioJuego(Interiores, Roca, ModoPrueba, Progreso):
    def __init__(self, ventana):
        self.ventana = ventana
        self.music_manager = MusicManager()
        self.mundos = MundoManager(self.music_manager)
        self.mapa = self.mundos.actual
        self.jugador = Personaje(100, 100)
        self.hud = HUD(self.jugador, ventana.get_width(), ventana.get_height())
        self.mensajes = Mensajes()
        self.sistema_misiones = SistemaMisiones(
            self.jugador,
            (
                mision
                for npc in self.mapa.npcs
                for mision in npc.misiones
            ),
        )
        self.jugador.sistema_misiones = self.sistema_misiones
        self.batalla = None
        self.enemigo_evitado = None
        self.nino = None
        self.objetos_ocultos = SistemaObjetosOcultos()
        self.eventos_absurdos = EventoAbsurdo()
        self.font_controles = pygame.font.SysFont("Arial", 16)
        self.cam_x = 0
        self.cam_y = 0
        self.ancho_area_juego = max(
            1, ventana.get_width() - self.hud.panel_width,
        )
        self.pantalla_nombre = True
        self.nombre_editando = ""
        self.diario_abierto = False
        self.pausa = MenuPausa(self)
        self.salir = False
        self.salas_reclamadas = set()
        self.font_nombre_titulo = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_nombre_texto = pygame.font.SysFont("Arial", 24)
        self._sectores_visitados = set()
        self.gestor_guardado = GestorGuardado()
        self._confirmar_nueva_partida = False
        self.rock_interaction_count = 0
        self.rock_test_access_unlocked = False
        self.rock_cinematic_seen = False
        self.rock_fissure_revealed = False
        self._rock_cinematic_active = False
        self._rock_cinematic_elapsed_ms = 0
        self._rock_cinematic_access_closed = False
        self._rock_shake_x = 0
        self._rock_shake_y = 0
        self._rock_cinematic_dialogue = ""
        self.mascara_secuencia_progreso = 0
        self.bibliotecario_visitas = 0
        self._perfil_normal_prueba = None
        self.official_world6_unlocked = False
        self.official_world7_unlocked = False
        self.official_world8_unlocked = False
        self.modo_prueba = False
        self.progreso_porcentaje = 0.0
        self.progreso_normal_porcentaje = 0.0
        self.test_completion_unlocked = False
        self.all_content_granted = False
        self._test_portal = None
        self.en_sala_castillo = False
        self.posicion_regreso_castillo = None
        self.en_casa = False
        self.casa_actual = None
        self.posicion_jugador_casa = None
        pygame.key.start_text_input()
        self._actualizar_porcentaje()

    def actualizar(self, delta_ms=16):
        if self.pausa.abierto or self.diario_abierto:
            return
        ahora = pygame.time.get_ticks()
        self.mensajes.actualizar(ahora)
        if self._rock_cinematic_active:
            self._actualizar_cinematica_roca(delta_ms)
            return
        if self.pantalla_nombre:
            return
        if self.hud.equipo_abierto:
            return
        if self.en_casa:
            self._actualizar_casa()
            return
        if self.en_sala_castillo:
            self._actualizar_sala_castillo()
            return
        if self.batalla is not None:
            misiones_antes = self.sistema_misiones.completed_npc_missions
            resultado = self.batalla.actualizar()
            if resultado == "escape":
                self.batalla = None
            if self.sistema_misiones.completed_npc_missions != misiones_antes:
                self._actualizar_porcentaje()
                self.guardar_partida()
            return

        self.jugador.actualizar(
            self.mapa, self.mapa.npcs,
            self.mapa.objetos + self.mapa.cofres, self.mensajes,
        )
        self._actualizar_exploracion()
        for enemigo in self.mapa.enemigos:
            enemigo.mover(
                self.mapa, self.jugador, delta_ms,
                perseguir=enemigo is not self.enemigo_evitado,
            )
        self._iniciar_encuentro_cercano()
        if self.batalla is None:
            delta_segundos = max(0, min(delta_ms, 100)) / 1000
            if self.nino and self.mapa.mundo_id not in (7, 8):
                evento_nino = self.nino.actualizar(
                    self.mapa, self.jugador, delta_segundos, ahora,
                )
                if evento_nino == "regreso":
                    self.mensajes.agregar(
                        f"Niño: {self.nino.mensaje}",
                    )
                if evento_nino:
                    self.guardar_partida(mostrar=False)
            self.objetos_ocultos.actualizar(
                self.jugador,
                (
                    entidad for entidad in (
                        *self.mapa.entidades_cercanas(
                            self.jugador.x, self.jugador.y, radio=3,
                        ),
                        *self.mapa.elementos_mision,
                    )
                    if hasattr(entidad, "oculto")
                ),
                self.mensajes,
                self.nino, ahora,
            )
            if not self.mensajes.lista:
                self.eventos_absurdos.actualizar(self.mensajes, ahora)

        self._actualizar_castillo_final()

        if (
            self.nino is None
            and self.sistema_misiones.completed_npc_missions >= 5
        ):
            self.nino = NinoCompanero(self.jugador.x, self.jugador.y)
            self.nino.reposicionar(
                self.mapa, self.jugador.x - TILE_SIZE, self.jugador.y,
            )
            self.mensajes.agregar("¡Alguien quiere acompañarte!")
            self.guardar_partida()

        ancho_mapa = self.mapa.ancho * TILE_SIZE
        alto_mapa = self.mapa.alto * TILE_SIZE
        self.cam_x = max(0, min(
            self.jugador.x + self.jugador.ancho // 2
            - self.ancho_area_juego // 2,
            ancho_mapa - self.ancho_area_juego,
        ))
        self.cam_y = max(0, min(
            self.jugador.y + self.jugador.alto // 2
            - self.ventana.get_height() // 2,
            alto_mapa - self.ventana.get_height(),
        ))

    def _registrar_secuencia_mascara(self, npc):
        if self.modo_prueba or any(
            objeto.nombre == "Máscara Antigua"
            for objeto in self.jugador.inventario.reliquias
        ):
            return False

        secuencia = (
            (1, "Cantero"),
            (3, "Coral"),
            (6, "Mara"),
            (8, "Cronista del Castillo"),
        )
        paso = self.mascara_secuencia_progreso
        if paso >= len(secuencia):
            return False
        encuentro = (npc.mundo_id, npc.nombre)
        if encuentro == secuencia[paso]:
            paso += 1
        elif encuentro == secuencia[0]:
            paso = 1
        elif encuentro in secuencia[:paso]:
            paso = 0
        else:
            return False

        self.mascara_secuencia_progreso = paso
        if paso == len(secuencia):
            from expansion_contenido import crear_equipo

            self.jugador.inventario.agregar(crear_equipo("Máscara Antigua"))
        return True

    def _registrar_interaccion_narrativa(self, npc):
        cambio = self._registrar_secuencia_mascara(npc)
        if npc.rol == "bibliotecario" and self.bibliotecario_visitas < 4:
            self.bibliotecario_visitas += 1
            self._sincronizar_bibliotecario()
            cambio = True
        return cambio

    def _sincronizar_bibliotecario(self):
        dialogos = (
            "No todavía.",
            "Aún no.",
            "Ya casi.",
            "Ya lo recuerdas.",
        )
        mapas = {
            id(mapa): mapa
            for mapa in (*self.mundos.mundos.values(), self.mapa)
        }
        for mapa in mapas.values():
            for npc in mapa.npcs:
                if npc.rol != "bibliotecario":
                    continue
                npc.oculto = self.bibliotecario_visitas >= len(dialogos)
                npc.dialogos = [
                    dialogos[min(self.bibliotecario_visitas, len(dialogos) - 1)]
                ]
                npc.dialogo_index = 0

    def _interactuar_marcador_mision(self):
        centro_jugador = pygame.Vector2(
            self.jugador.x + self.jugador.ancho / 2,
            self.jugador.y + self.jugador.alto / 2,
        )
        marcadores = [
            (
                centro_jugador.distance_to(
                    (marcador.x + TILE_SIZE / 2, marcador.y + TILE_SIZE / 2),
                ),
                marcador,
            )
            for marcador in self.mapa.elementos_mision
            if not marcador.oculto and not marcador.recogido
        ]
        if not marcadores:
            return False
        distancia, marcador = min(marcadores, key=lambda par: par[0])
        if distancia > TILE_SIZE * 1.5:
            return False
        marcador.recogido = True
        self.sistema_misiones.registrar_evento(
            marcador.tipo_evento, self.mapa.mundo_id,
            evento_id=marcador.id, objetivo=marcador.tipo_evento,
            mensajes=self.mensajes,
        )
        self.mensajes.agregar(f"Investigaste {marcador.nombre}.")
        self._actualizar_porcentaje()
        self.guardar_partida(mostrar=False)
        return True

    def _actualizar_castillo_final(self):
        castillo = self.mapa.castillo
        if castillo is None or self.mapa.mundo_id < 7:
            return
        mundo_id = self.mapa.mundo_id
        jefe_derrotado = self.mapa.actualizar_estado_castillo()
        if castillo.desbloqueado and castillo.jefe \
                and not castillo.jefe.derrotado:
            castillo.jefe.activo = False
        if castillo.desbloqueado and not castillo.mensaje_desbloqueo_mostrado:
            castillo.mensaje_desbloqueo_mostrado = True
            self.mensajes.agregar(
                "Todos los enemigos han sido derrotados. "
                "El castillo se ha desbloqueado."
            )
        if jefe_derrotado and mundo_id == 8:
            for cofre in self.mapa.cofres:
                if getattr(cofre, "revelar_solo_jefe", False):
                    cofre.oculto = False
        if jefe_derrotado and not castillo.mensaje_victoria_mostrado:
            castillo.mensaje_victoria_mostrado = True
            if self.modo_prueba:
                mensaje = (
                    "Derrotaste al jefe durante la visita de prueba; "
                    "no cuenta como progreso oficial."
                )
            elif mundo_id == 7:
                self.official_world8_unlocked = True
                self.mundos.mundos_desbloqueados.add(8)
                self._crear_portal_mundo8()
                mensaje = "¡Jefe derrotado! Se abrió el portal al Mundo 8."
            else:
                mensaje = (
                    "¡Has derrotado al Guardián del Mundo Final! "
                    "La armadura legendaria está en el cofre."
                )
            self.mensajes.agregar(mensaje)
            self.guardar_partida(mostrar=False)

    def _iniciar_encuentro_cercano(self):
        jugador_centro = pygame.Vector2(
            self.jugador.x + self.jugador.ancho / 2,
            self.jugador.y + self.jugador.alto / 2,
        )
        for enemigo in self.mapa.enemigos:
            if abs(enemigo.x - self.jugador.x) > TILE_SIZE * 3 \
                    or abs(enemigo.y - self.jugador.y) > TILE_SIZE * 3:
                continue
            if enemigo.derrotado or not enemigo.activo:
                continue
            centro_enemigo = pygame.Vector2(
                enemigo.x + TILE_SIZE / 2,
                enemigo.y + TILE_SIZE / 2,
            )
            distancia = jugador_centro.distance_to(centro_enemigo)
            if enemigo is self.enemigo_evitado:
                if distancia <= TILE_SIZE * 3:
                    continue
                self.enemigo_evitado = None
            if distancia <= TILE_SIZE * 1.5:
                self.batalla = Batalla(
                    self.jugador, enemigo, self.mensajes,
                    self.sistema_misiones,
                    recompensas_habilitadas=not self.modo_prueba,
                )
                self.mensajes.agregar(f"¡Te encontraste con {enemigo.nombre}!")
                return

    def _actualizar_exploracion(self):
        sector = (
            self.mapa.mundo_id,
            int(self.jugador.x // (TILE_SIZE * 10)),
            int(self.jugador.y // (TILE_SIZE * 10)),
        )
        if sector not in self._sectores_visitados:
            self._sectores_visitados.add(sector)
            misiones_antes = self.sistema_misiones.completed_npc_missions
            self.sistema_misiones.registrar_evento(
                "explorar", self.mapa.mundo_id,
                evento_id=sector,
            )
            if self.sistema_misiones.completed_npc_missions != misiones_antes:
                self._actualizar_porcentaje()
                self.guardar_partida()

    def _interactuar(self):
        """Todo lo que puede hacer la tecla E en el mapa."""
        if self.mensajes.lista:
            self.mensajes.avanzar()
        elif self._interactuar_marcador_mision():
            return
        elif self.mapa.mundo_id == 1 and self._test_portal \
                and self._test_portal.cerca_de(self.jugador):
            if self.mundos.transicionar(
                self.jugador, 7, self._test_portal, modo_prueba=True,
            ):
                self._al_cambiar_mundo(7, modo_prueba=True)
        elif self.mapa.castillo and self.mapa.castillo.cerca_de(self.jugador):
            self.sistema_misiones.registrar_evento(
                "castillo", self.mapa.mundo_id,
                evento_id=f"mundo_{self.mapa.mundo_id}_castillo",
            )
            if self.mapa.mundo_id == 8:
                self.sistema_misiones.registrar_evento(
                    "salon", self.mapa.mundo_id,
                    evento_id="mundo_8_salon",
                )
            if self.mapa.mundo_id in range(1, 7):
                completadas, total = self._progreso_misiones_regulares(
                    self.mapa.mundo_id,
                )
                if completadas < total:
                    self.mensajes.agregar(
                        "El castillo está cerrado: completa las misiones "
                        f"no secretas del mundo ({completadas}/{total})."
                    )
                else:
                    self.mapa.castillo.desbloquear()
                    self._entrar_sala_castillo()
            elif not self.mapa.castillo.desbloqueado:
                self.mensajes.agregar(
                    "La puerta está sellada. Derrota a todos los enemigos de la zona."
                )
            elif self.mapa.castillo.jefe and not self.mapa.castillo.jefe.derrotado:
                jefe = self.mapa.castillo.jefe
                jefe.activo = True
                self.batalla = Batalla(
                    self.jugador, jefe, self.mensajes,
                    self.sistema_misiones,
                    recompensas_habilitadas=not self.modo_prueba,
                )
            else:
                self.mensajes.agregar(
                    "El castillo está en silencio. Ya venciste al jefe final."
                )
        elif (casa := self._casa_cercana()) is not None:
            self._entrar_casa(casa)
        elif (
            self.mapa.generador_curacion
            and self.mapa.generador_curacion.cerca_de(self.jugador)
            and not any(
                puerta.cerca_de(self.jugador)
                for puerta in self.mapa.puertas
            )
        ):
            vida_anterior = self.jugador.vida
            self.jugador.vida = min(
                self.jugador.vida_maxima, self.jugador.vida + 10,
            )
            recuperada = self.jugador.vida - vida_anterior
            if recuperada:
                self.mensajes.agregar(
                    f"El generador distorsionado restauró {recuperada} HP."
                )
            else:
                self.mensajes.agregar("El generador ya está cargado. Tienes toda tu vida.")
        elif (
            any(puerta.cerca_de(self.jugador) for puerta in self.mapa.puertas)
            and not (
                self.mapa.mundo_id == 1
                and self._jugador_cerca_roca()
            )
        ):
            puerta = next(puerta for puerta in self.mapa.puertas
                          if puerta.cerca_de(self.jugador))
            destino = puerta.destino
            if destino == 7 and not (
                self.official_world7_unlocked
                or self.modo_prueba and self.rock_test_access_unlocked
            ):
                self.mensajes.agregar(
                    "El acceso oficial al mundo final requiere completar el 100%. "
                    "Usa la roca para la visita de prueba."
                )
            elif destino == 8 and not (
                self.official_world8_unlocked
                or self.modo_prueba and self.rock_test_access_unlocked
            ):
                self.mensajes.agregar(
                    "El Mundo 8 se abre al derrotar oficialmente al jefe del Mundo 7."
                )
            elif self.mundos.transicionar(
                self.jugador, destino, puerta,
                modo_prueba=self.modo_prueba,
            ):
                self._al_cambiar_mundo(
                    destino, modo_prueba=self.mundos.modo_prueba,
                )
        elif self.mapa.elemento_secreto and pygame.Rect(
            self.jugador.x, self.jugador.y,
            self.jugador.ancho, self.jugador.alto,
        ).inflate(TILE_SIZE, TILE_SIZE).colliderect(self.mapa.elemento_secreto.rect):
            self._interactuar_roca()
        elif (
            self.modo_prueba
            and self.mapa.mundo_id == 8
            and any(
                cofre.id == "mundo_8_recompensa_jefe"
                and not cofre.oculto
                and pygame.Rect(
                    self.jugador.x, self.jugador.y,
                    self.jugador.ancho, self.jugador.alto,
                ).inflate(TILE_SIZE, TILE_SIZE).colliderect(
                    pygame.Rect(
                        cofre.x, cofre.y, TILE_SIZE, TILE_SIZE,
                    )
                )
                for cofre in self.mapa.cofres
            )
        ):
            self.mensajes.agregar(
                "Cofre de prueba: la recompensa no se entrega en una visita."
            )
        else:
            misiones_antes = self.sistema_misiones.completed_npc_missions
            cofres_antes = sum(cofre.abierto for cofre in self.mapa.cofres)
            progreso_mascara_cambio = self.jugador.interactuar(
                self.mapa.npcs,
                self.mapa.objetos + self.mapa.cofres,
                self.mensajes,
                self.sistema_misiones,
                on_npc_interaction=self._registrar_interaccion_narrativa,
            )
            cofres_despues = sum(cofre.abierto for cofre in self.mapa.cofres)
            if cofres_despues != cofres_antes:
                self._actualizar_porcentaje()
            if self.sistema_misiones.completed_npc_missions != misiones_antes:
                self._actualizar_porcentaje()
            if (
                cofres_despues != cofres_antes
                or self.sistema_misiones.completed_npc_missions != misiones_antes
                or progreso_mascara_cambio
            ):
                self.guardar_partida()

    def procesar_evento(self, evento):
        if self._rock_cinematic_active:
            return
        if self.pantalla_nombre:
            if evento.type == pygame.TEXTINPUT:
                self.nombre_editando = (self.nombre_editando + evento.text)[:20]
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_BACKSPACE:
                    self.nombre_editando = self.nombre_editando[:-1]
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if self.gestor_guardado.existe:
                        if not self._confirmar_nueva_partida:
                            self._confirmar_nueva_partida = True
                            return
                        try:
                            self.gestor_guardado.respaldar()
                        except OSError:
                            logging.exception("No se pudo respaldar la partida.")
                            self.mensajes.agregar(
                                "No se pudo respaldar la partida anterior."
                            )
                            return
                    self.jugador.nombre = self.nombre_editando.strip() or "Aventurero"
                    self.pantalla_nombre = False
                    pygame.key.stop_text_input()
                    self.sistema_misiones.mundos_descubiertos.add(
                        self.mapa.mundo_id,
                    )
                    self._actualizar_exploracion()
                    self._actualizar_porcentaje()
                    self.guardar_partida()
                elif evento.key == pygame.K_F9:
                    self.cargar_partida()
            return
        if self.pausa.abierto:
            self.pausa.procesar_evento(evento)
            return
        if self.diario_abierto:
            if evento.type == pygame.KEYDOWN and evento.key in (
                pygame.K_j, pygame.K_ESCAPE,
            ):
                self.diario_abierto = False
            return
        if self.en_sala_castillo:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_e and self._cerca_tesoro_sala():
                    self._reclamar_tesoro_sala()
                elif evento.key in (pygame.K_e, pygame.K_ESCAPE):
                    self._salir_sala_castillo()
            return
        if self.en_casa:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_e:
                    if self.mensajes.lista:
                        self.mensajes.avanzar()
                    else:
                        self._interactuar_casa()
                elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self._salir_casa()
            return
        if self.hud.equipo_abierto:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                accion = self.hud.manejar_clic_equipo(
                    evento.pos, self.jugador,
                )
                if accion and accion[0] == "equipar":
                    self.mensajes.agregar(f"{accion[1].nombre} equipado.")
                    self.guardar_partida(mostrar=False)
                return
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_ESCAPE, pygame.K_g):
                    self.hud.equipo_abierto = False
                elif evento.key in (
                    pygame.K_1, pygame.K_2, pygame.K_3,
                    pygame.K_4, pygame.K_5,
                ):
                    pestanas = (
                        "Equipo", "Armaduras", "Botas", "Escudos",
                        "Reliquias",
                    )
                    self.hud.equipo_pestana = pestanas[
                        evento.key - pygame.K_1
                    ]
                    self.hud.equipo_seleccion = 0
                elif evento.key in (pygame.K_UP, pygame.K_DOWN):
                    delta = -1 if evento.key == pygame.K_UP else 1
                    objetos = self.hud._objetos_equipo_visibles
                    self.hud.equipo_seleccion = min(
                        max(0, len(objetos) - 1),
                        max(0, self.hud.equipo_seleccion + delta),
                    )
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    objetos = self.hud._objetos_equipo_visibles
                    if objetos and self.hud.equipo_seleccion < len(objetos):
                        objeto = objetos[self.hud.equipo_seleccion]
                        if self.jugador.equipar(objeto.tipo, objeto):
                            self.mensajes.agregar(
                                f"{objeto.nombre} equipado."
                            )
                            self.guardar_partida(mostrar=False)
            return
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            accion = self.hud.manejar_clic_equipo(
                evento.pos, self.jugador,
            )
            if accion and accion[0] == "abrir":
                self.hud.equipo_abierto = True
            return
        if self.batalla is not None:
            resultado_evento = self.batalla.procesar_evento(evento)
            if resultado_evento == "continuar":
                # Tras huir o perder, el enemigo vuelve a su sitio y da un respiro.
                if self.batalla.resultado in ("escape", "derrota"):
                    self.enemigo_evitado = self.batalla.enemigo
                    if self.batalla.resultado == "derrota":
                        self.batalla.enemigo.volver_al_origen()
                self.batalla = None
            return
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_ESCAPE:
            self.pausa.abrir()
            return
        if evento.key == pygame.K_j:
            self.diario_abierto = not self.diario_abierto
            return
        if evento.key == pygame.K_g:
            self.hud.equipo_abierto = True
            self.hud.equipo_pestana = "Equipo"
            return
        if evento.key == pygame.K_F5:
            self.guardar_partida()
            return
        if evento.key == pygame.K_F9:
            self.cargar_partida()
            return
        if evento.key == pygame.K_SPACE and self.mensajes.lista:
            self.mensajes.avanzar()
            return
        if evento.key == pygame.K_e:
            self._interactuar()
        elif evento.key == pygame.K_p:
            if self.nino:
                if self.nino.quedarse():
                    self.mensajes.agregar("El niño decidió seguirte.")
                else:
                    self.mensajes.agregar("El niño se quedó aquí.")
            else:
                self.mensajes.agregar(
                    "El niño aparecerá cuando completes 5 misiones de NPC."
                )
        elif evento.key == pygame.K_i:
            self.hud.inventario_abierto = not self.hud.inventario_abierto
            if not self.hud.inventario_abierto:
                self.hud.inventario_offset = 0
        elif evento.key == pygame.K_q:
            armas = self.jugador.inventario.armas
            if armas:
                indice = next(
                    (
                        indice for indice, arma in enumerate(armas)
                        if arma is self.jugador.arma_equipada
                    ),
                    -1,
                )
                self.jugador.arma_equipada = armas[(indice + 1) % len(armas)]
                self.mensajes.agregar(
                    f"Arma equipada: {self.jugador.arma_equipada.nombre}."
                )
                self.guardar_partida(mostrar=False)
        elif evento.key == pygame.K_b:
            baya = next(
                (
                    objeto for objeto in self.jugador.inventario.objetos
                    if objeto.nombre == "Bayas curativas"
                    and objeto.quantity > 0
                ),
                None,
            )
            if baya is None:
                self.mensajes.agregar("No tienes bayas curativas.")
            elif baya.usar(self.jugador, mensajes=self.mensajes):
                if baya.quantity == 0:
                    self.jugador.inventario.remover(baya)
                self.guardar_partida(mostrar=False)
            else:
                self.mensajes.agregar("Ya tienes toda la vida.")
        elif self.hud.inventario_abierto and evento.key == pygame.K_DOWN:
            self.hud.desplazar_inventario(1)
        elif self.hud.inventario_abierto and evento.key == pygame.K_UP:
            self.hud.desplazar_inventario(-1)
        elif self.hud.inventario_abierto and evento.key == pygame.K_k:
            armaduras = self.jugador.inventario.armaduras
            if armaduras:
                nombres = [armadura.nombre for armadura in armaduras]
                actual = self.jugador.armadura_equipada
                indice = nombres.index(actual) if actual in nombres else -1
                self.jugador.armadura_equipada = nombres[
                    (indice + 1) % len(nombres)
                ]
                self.mensajes.agregar(
                    f"Armadura equipada: {self.jugador.armadura_equipada}."
                )
                self.guardar_partida()

    def dibujar(self):
        if self.pantalla_nombre:
            self._dibujar_pantalla_nombre()
            return
        if self.en_sala_castillo:
            self._dibujar_sala_castillo()
            self.mensajes.dibujar(self.ventana)
            pygame.display.flip()
            return
        if self.en_casa:
            self._dibujar_casa()
            self.mensajes.dibujar(self.ventana)
            pygame.display.flip()
            return
        # limpiar pantalla
        self.ventana.fill((0, 0, 0))
        cam_x = self.cam_x + self._rock_shake_x
        cam_y = self.cam_y + self._rock_shake_y

        # dibujar mapa
        self.mapa.dibujar(self.ventana, cam_x, cam_y,
                          self.ancho_area_juego, self.ventana.get_height())

        # dibujar NPCs
        for npc in self.mapa.npcs:
            npc.dibujar(self.ventana, cam_x, cam_y)

        for puerta in self.mapa.puertas:
            puerta.dibujar(self.ventana, cam_x, cam_y)
        if self._test_portal and self.mapa.mundo_id == 1:
            self._test_portal.dibujar(self.ventana, cam_x, cam_y)
        if self.mapa.elemento_secreto:
            self.mapa.elemento_secreto.fisurada = (
                self.mapa.mundo_id == 1 and self.rock_fissure_revealed
                and (
                    not self._rock_cinematic_active
                    or self._rock_cinematic_elapsed_ms >= 8_000
                )
            )
            self.mapa.elemento_secreto.dibujar(
                self.ventana, cam_x, cam_y,
            )

        # dibujar objetos
        for obj in self.mapa.objetos:
            if not obj.recogido:
                obj.dibujar(self.ventana, cam_x, cam_y)

        for enemigo in self.mapa.enemigos:
            enemigo.dibujar(self.ventana, cam_x, cam_y)

        if self.nino and self.mapa.mundo_id not in (7, 8):
            self.nino.dibujar(self.ventana, cam_x, cam_y)

        # dibujar jugador
        self.jugador.dibujar(self.ventana, cam_x, cam_y)

        if self._rock_cinematic_active:
            transcurrido = self._rock_cinematic_elapsed_ms
            alfa = 0
            if transcurrido < 900:
                alfa = round(180 * (1 - transcurrido / 900))
            elif transcurrido > 14_100:
                alfa = round(180 * (transcurrido - 14_100) / 900)
            if alfa:
                velo = pygame.Surface(
                    self.ventana.get_size(), pygame.SRCALPHA,
                )
                velo.fill((2, 4, 15, alfa))
                self.ventana.blit(velo, (0, 0))
            if self._rock_cinematic_dialogue:
                texto = self.font_nombre_texto.render(
                    self._rock_cinematic_dialogue, True,
                    (220, 235, 255),
                )
                self.ventana.blit(
                    texto,
                    texto.get_rect(
                        center=(
                            self.ancho_area_juego // 2,
                            self.ventana.get_height() - 62,
                        ),
                    ),
                )

        if not self._rock_cinematic_active:
            if self.hud:
                self.hud.dibujar(self.ventana)
                if self.hud.equipo_abierto:
                    self.hud.dibujar_equipo(self.ventana, self.jugador)
                if self.diario_abierto:
                    self.hud.dibujar_diario(
                        self.ventana, self.sistema_misiones, self.mundos,
                    )

            controles = self.font_controles.render(
                "WASD mover  E usar  Q arma  B baya  I inventario  J diario  P niño  ESC pausa",
                True,
                (255, 255, 255),
            )
            fondo_controles = pygame.Surface(
                (controles.get_width() + 16, controles.get_height() + 10),
                pygame.SRCALPHA,
            )
            fondo_controles.fill((12, 16, 24, 190))
            self.ventana.blit(fondo_controles, (8, 8))
            self.ventana.blit(controles, (16, 13))
            self.mensajes.dibujar(self.ventana)

        if self.batalla is not None:
            self.batalla.dibujar(self.ventana)
        if self.pausa.abierto:
            self.pausa.dibujar(self.ventana)

        # refrescar pantalla
        pygame.display.flip()

    def cerrar(self):
        if not self.pantalla_nombre:
            self.guardar_partida(mostrar=False)
        self.music_manager.close()

    def _al_cambiar_mundo(self, destino, modo_prueba=False):
        venia_de_prueba = self.modo_prueba
        self.mapa = self.mundos.actual
        self._sincronizar_bibliotecario()
        self.modo_prueba = modo_prueba
        if modo_prueba and destino == 7:
            self._activar_perfil_prueba()
        else:
            self.sistema_misiones.progreso_suspendido = modo_prueba
        if modo_prueba and destino == 7:
            self._crear_portal_prueba_mundo8()
            self._crear_portal_prueba_regreso_principal()
        if modo_prueba and destino == 8:
            self._crear_portal_prueba_regreso()
        self.jugador.x, self.jugador.y = self.jugador.spawn_x, self.jugador.spawn_y
        if not modo_prueba:
            self.sistema_misiones.mundos_descubiertos.add(destino)
            self.sistema_misiones.registrar_evento(
                "explorar", destino, evento_id=(destino, 0, 0),
            )
            if destino in (2, 4):
                self.sistema_misiones.registrar_evento(
                    "tormenta" if destino == 2 else "nieve",
                    destino, evento_id=(destino, "clima"),
                )
        for npc in self.mapa.npcs:
            for mision in npc.misiones:
                self.sistema_misiones.registrar(mision)
        for mision in self.mapa.misiones:
            self.sistema_misiones.registrar(mision)
        if venia_de_prueba and not modo_prueba and destino == 1:
            self._restaurar_perfil_normal_prueba()
        if self.nino:
            self.nino.reposicionar(
                self.mapa, self.jugador.x - TILE_SIZE, self.jugador.y,
            )
        self.enemigo_evitado = None
        self.mensajes.agregar(
            f"Entraste a {self.mapa.nombre}"
            + (" en modo de prueba." if modo_prueba else ".")
        )
        self._actualizar_porcentaje()
        self.guardar_partida()

    def guardar_partida(self, mostrar=True):
        if self.modo_prueba:
            if mostrar:
                self.mensajes.agregar(
                    "El modo de prueba no guarda cambios del progreso normal."
                )
            return True
        try:
            self.gestor_guardado.guardar(self)
        except (OSError, TypeError, ValueError) as error:
            logging.exception("No se pudo guardar la partida: %s", error)
            if mostrar:
                self.mensajes.agregar(f"No se pudo guardar la partida: {error}")
            return False
        if mostrar:
            self.mensajes.agregar("Partida guardada.")
        return True

    def cargar_partida(self):
        if not self.gestor_guardado.existe:
            self.mensajes.agregar("No hay una partida guardada.")
            return False
        try:
            if not self.gestor_guardado.cargar(self):
                self.mensajes.agregar("No hay una partida guardada.")
                return False
        except (OSError, ValueError, KeyError, TypeError) as error:
            logging.exception("No se pudo cargar la partida: %s", error)
            self.mensajes.agregar(f"No se pudo cargar la partida: {error}")
            return False
        self._test_portal = None
        if self.rock_test_access_unlocked:
            self._crear_portal_prueba()
        self._actualizar_porcentaje()
        self.cam_x = 0
        self.cam_y = 0
        self.mensajes.agregar("Partida cargada.")
        return True

    def _dibujar_pantalla_nombre(self):
        self.ventana.fill((38, 74, 45))
        panel = pygame.Rect(
            self.ventana.get_width() // 2 - 250,
            self.ventana.get_height() // 2 - 120,
            500, 240,
        )
        pygame.draw.rect(self.ventana, (18, 25, 24), panel, border_radius=16)
        pygame.draw.rect(self.ventana, (226, 196, 118), panel, 3, border_radius=16)
        texto = self.font_nombre_titulo.render("¿Cómo te llamas?", True, (255, 255, 255))
        self.ventana.blit(texto, texto.get_rect(center=(panel.centerx, panel.y + 58)))
        campo = pygame.Rect(panel.x + 55, panel.y + 100, panel.width - 110, 44)
        pygame.draw.rect(self.ventana, (245, 245, 235), campo, border_radius=6)
        nombre = self.nombre_editando or "Escribe tu nombre..."
        color = (55, 55, 55) if self.nombre_editando else (135, 135, 135)
        entrada = self.font_nombre_texto.render(nombre, True, color)
        self.ventana.blit(entrada, (campo.x + 12, campo.y + 7))
        if self._confirmar_nueva_partida:
            ayudas = ("ENTER otra vez: empezar de cero", "F9: continuar mi partida")
        elif self.gestor_guardado.existe:
            ayudas = ("F9: continuar partida", "ENTER: partida nueva")
        else:
            ayudas = ("ENTER: comenzar",)
        for indice, texto_ayuda in enumerate(ayudas):
            ayuda = self.font_nombre_texto.render(
                texto_ayuda, True, (235, 220, 180),
            )
            self.ventana.blit(
                ayuda,
                ayuda.get_rect(center=(panel.centerx, panel.y + 174 + indice * 30)),
            )
        self.mensajes.dibujar(self.ventana)
        pygame.display.flip()
