import random

import pygame


class InterfazCombate:
    def __init__(self, jugador, enemigo):
        self.jugador = jugador
        self.enemigo = enemigo
        self.font_titulo = pygame.font.SysFont("Arial", 30, bold=True)
        self.font = pygame.font.SysFont("Arial", 20)
        self.font_chica = pygame.font.SysFont("Arial", 16)
        self.botones = {}
        self.filas_objetos = []
        self.filas_armas = []

    def _texto(self, superficie, texto, posicion, color=(245, 245, 245), fuente=None):
        fuente = fuente or self.font
        superficie.blit(fuente.render(str(texto), True, color), posicion)

    def _barra(self, superficie, rect, valor, maximo, color):
        pygame.draw.rect(superficie, (55, 57, 65), rect, border_radius=5)
        ancho = int(rect.width * max(0, min(1, valor / max(1, maximo))))
        if ancho:
            pygame.draw.rect(
                superficie, color, (rect.x, rect.y, ancho, rect.height),
                border_radius=5,
            )

    def _boton(self, superficie, clave, texto, rect, color):
        self.botones[clave] = rect
        pygame.draw.rect(superficie, color, rect, border_radius=7)
        pygame.draw.rect(superficie, (235, 235, 235), rect, 1, border_radius=7)
        etiqueta = self.font.render(texto, True, (255, 255, 255))
        superficie.blit(etiqueta, etiqueta.get_rect(center=rect.center))

    def dibujar(
        self, ventana, mensaje, resultado=None, objetos=(), armas=(),
        mostrar_objetos=False, daño_arma=None, estado_especial=None,
        estado_esquiva=None,
    ):
        ancho = min(900, ventana.get_width() - 32)
        alto = min(650, ventana.get_height() - 32)
        panel = pygame.Rect(
            (ventana.get_width() - ancho) // 2,
            (ventana.get_height() - alto) // 2,
            ancho,
            alto,
        )
        oscurecer = pygame.Surface(ventana.get_size(), pygame.SRCALPHA)
        oscurecer.fill((5, 7, 15, 210))
        ventana.blit(oscurecer, (0, 0))
        pygame.draw.rect(ventana, (26, 31, 43), panel, border_radius=14)
        pygame.draw.rect(ventana, (215, 185, 105), panel, 2, border_radius=14)

        izquierda = panel.x + 30
        derecha = panel.x + panel.width // 2 + 20
        y = panel.y + 24
        self._texto(ventana, "COMBATE", (izquierda, y), (245, 205, 105), self.font_titulo)

        enemigo = self.enemigo
        self._texto(
            ventana,
            f"ENEMIGO: {enemigo.nombre}  NIVEL {enemigo.nivel}",
            (izquierda, y + 55),
        )
        self._texto(
            ventana, f"HP: {enemigo.vida} / {enemigo.vida_maxima}",
            (izquierda, y + 86),
        )
        self._barra(
            ventana,
            pygame.Rect(izquierda, y + 116, panel.width - 60, 20),
            enemigo.vida,
            enemigo.vida_maxima,
            (210, 65, 75),
        )
        cuadrado = pygame.Rect(panel.right - 90, y + 55, 32, 32)
        if enemigo.sprite_combate is not None:
            ventana.blit(
                enemigo.sprite_combate,
                enemigo.sprite_combate.get_rect(center=cuadrado.center),
            )
        else:
            pygame.draw.rect(ventana, (82, 80, 96), cuadrado)
        self._texto(
            ventana, f"Zona: {enemigo.dificultad_zona}",
            (izquierda, y + 147), (190, 195, 210), self.font_chica,
        )

        jugador_y = y + 185
        self._texto(ventana, "JUGADOR", (izquierda, jugador_y))
        self._texto(
            ventana, f"HP: {self.jugador.vida} / {self.jugador.vida_maxima}",
            (izquierda, jugador_y + 29),
        )
        self._barra(
            ventana,
            pygame.Rect(izquierda, jugador_y + 58, panel.width - 60, 18),
            self.jugador.vida,
            self.jugador.vida_maxima,
            (65, 205, 105),
        )

        weapon = self.jugador.arma_equipada
        ataques = weapon.attacks_per_second
        self._texto(ventana, f"ARMA: {weapon.nombre}", (izquierda, jugador_y + 89))
        self._texto(
            ventana,
            f"Daño: {weapon.damage if daño_arma is None else daño_arma}   "
            f"Velocidad: {ataques:.1f} golpes/s   "
            f"Cooldown: {weapon.attack_cooldown:.0f} ms",
            (izquierda, jugador_y + 117),
            (215, 215, 225),
            self.font_chica,
        )
        armadura = next(
            (
                objeto for objeto in self.jugador.inventario.armaduras
                if objeto.nombre == self.jugador.armadura_equipada
                and objeto.quantity > 0
            ),
            None,
        )
        defensa = armadura.defense if armadura else 0
        nombre_armadura = armadura.nombre if armadura else "Ninguna"
        self._texto(
            ventana,
            f"Armadura: {nombre_armadura}  Defensa: {defensa}%",
            (izquierda, jugador_y + 139),
            (190, 205, 225),
            self.font_chica,
        )

        lista_y = jugador_y + 163
        self._texto(
            ventana, "ARMAS (1-5; Q: SIGUIENTE)",
            (izquierda, lista_y), (245, 205, 105),
        )
        self.filas_armas.clear()
        for indice, arma in enumerate(armas[:5]):
            rect = pygame.Rect(izquierda, lista_y + 27 + indice * 23, panel.width // 2 - 48, 21)
            self.filas_armas.append((rect, arma))
            seleccion = arma is weapon
            fondo = (86, 95, 73) if seleccion else (42, 48, 61)
            pygame.draw.rect(ventana, fondo, rect, border_radius=4)
            self._texto(
                ventana,
                f"{indice + 1}. {arma.nombre} x{arma.quantity}  "
                f"D:{arma.damage}  "
                f"{arma.attacks_per_second:.1f}/s",
                (rect.x + 5, rect.y + 1),
                fuente=self.font_chica,
            )

        lista_x = derecha
        self._texto(
            ventana,
            "OBJETOS (clic para usar)" if mostrar_objetos else "OBJETOS (pulsa el botón)",
            (lista_x, lista_y),
            (245, 205, 105),
        )
        self.filas_objetos.clear()
        for indice, objeto in enumerate(objetos[:4] if mostrar_objetos else ()):
            rect = pygame.Rect(
                lista_x, lista_y + 27 + indice * 42,
                panel.right - lista_x - 28, 42,
            )
            self.filas_objetos.append((rect, objeto))
            pygame.draw.rect(ventana, (42, 48, 61), rect, border_radius=4)
            datos = f"x{objeto.quantity}"
            datos = f"{objeto.tipo} {datos}"
            if objeto.healing:
                datos += f"  cura {objeto.healing}"
            if objeto.damage:
                datos += f"  daño {objeto.damage}"
            self._texto(
                ventana, f"{objeto.nombre}  {datos}",
                (rect.x + 7, rect.y + 3), fuente=self.font_chica,
            )
            descripcion = objeto.descripcion[:35]
            self._texto(
                ventana, descripcion,
                (rect.x + 7, rect.y + 21), (170, 180, 195), self.font_chica,
            )

        botones_y = panel.bottom - 82
        if estado_especial is not None:
            self._texto(
                ventana, estado_especial,
                (izquierda, botones_y - 43), (195, 215, 235),
                self.font_chica,
            )
        if estado_esquiva is not None:
            self._texto(
                ventana, estado_esquiva,
                (izquierda, botones_y - 24), (195, 215, 235),
                self.font_chica,
            )
        boton_ancho = min(190, (panel.width - 90) // 3)
        espacio = (panel.width - 60 - boton_ancho * 3) // 2
        self.botones.clear()
        if resultado is None:
            self._boton(
                ventana, "atacar", "MANTENER / ATACAR",
                pygame.Rect(izquierda, botones_y, boton_ancho, 46), (145, 55, 58),
            )
            self._boton(
                ventana, "objetos", "OBJETOS",
                pygame.Rect(izquierda + boton_ancho + espacio, botones_y, boton_ancho, 46),
                (63, 100, 148),
            )
            self._boton(
                ventana, "escapar", "ESCAPAR",
                pygame.Rect(izquierda + 2 * (boton_ancho + espacio), botones_y, boton_ancho, 46),
                (91, 93, 105),
            )
        else:
            etiqueta = "VICTORIA - E/ENTER para seguir" if resultado == "victoria" else "DERROTA - R para volver"
            self._texto(
                ventana, etiqueta,
                (izquierda, botones_y + 10), (245, 205, 105), self.font,
            )

        self._texto(
            ventana, mensaje,
            (izquierda, panel.bottom - 28), (245, 230, 170), self.font_chica,
        )

    def manejar_clic(self, posicion):
        for rect, arma in self.filas_armas:
            if rect.collidepoint(posicion):
                return "arma", arma
        for rect, objeto in self.filas_objetos:
            if rect.collidepoint(posicion):
                return "objeto", objeto
        for nombre, rect in self.botones.items():
            if rect.collidepoint(posicion):
                return nombre, None
        return None, None


class Batalla:
    PROBABILIDAD_CRITICO = 0.15
    MULTIPLICADOR_CRITICO = 2.0
    ENERGIA_MAXIMA = 100
    REGENERACION_ENERGIA_POR_SEGUNDO = 4
    ATAQUES_ESPECIALES = {
        "golpe_cargado": {
            "nombre": "Golpe cargado",
            "multiplicador_daño": 2.5,
            "coste_energia": 25,
            "recarga_ms": 5000,
        },
    }
    DURACION_ESQUIVA_MS = 450
    RECARGA_ESQUIVA_MS = 1800

    def __init__(
        self, jugador, enemigo, mensajes, sistema_misiones, *,
        recompensas_habilitadas=True,
    ):
        self.jugador = jugador
        self.enemigo = enemigo
        self.mensajes = mensajes
        self.sistema_misiones = sistema_misiones
        self.recompensas_habilitadas = recompensas_habilitadas
        self.interfaz = InterfazCombate(jugador, enemigo)
        self.resultado = None
        self.mensaje = "¡Apareció un enemigo! Mantén SPACE o el botón de ataque."
        self.ataque_mouse = False
        self.siguiente_ataque_jugador = 0
        self.siguiente_ataque_enemigo = pygame.time.get_ticks() + enemigo.intervalo_ataque
        self.recompensa_entregada = False
        self.objetos_abiertos = False
        self.recargas_especiales = {
            identificador: 0
            for identificador in self.ATAQUES_ESPECIALES
        }
        self.especial_pulsado = False
        self.esquiva_pulsada = False
        self.esquiva_hasta = 0
        self.siguiente_esquiva = 0
        self.ultima_ataque_critico = False
        self._energia_regenerada = 0.0
        self._ultima_actualizacion_energia = pygame.time.get_ticks()

    def procesar_evento(self, evento, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if evento.type == pygame.KEYUP:
            if evento.key == pygame.K_SPACE:
                self.ataque_mouse = False
            elif evento.key == pygame.K_f:
                self.especial_pulsado = False
            elif evento.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.esquiva_pulsada = False
            return
        if evento.type == pygame.KEYDOWN:
            if self.resultado == "victoria" and evento.key in (pygame.K_e, pygame.K_RETURN):
                return "continuar"
            if self.resultado == "derrota" and evento.key == pygame.K_r:
                self.jugador.vida = self.jugador.vida_maxima
                self.jugador.x = self.jugador.spawn_x
                self.jugador.y = self.jugador.spawn_y
                return "continuar"
            if self.resultado is not None:
                return
            if evento.key == pygame.K_ESCAPE:
                self.resultado = "escape"
                return "continuar"
            if evento.key == pygame.K_f:
                if not self.especial_pulsado:
                    self.especial_pulsado = True
                    self.usar_ataque_especial("golpe_cargado", ahora)
                return
            if evento.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                if not self.esquiva_pulsada:
                    self.esquiva_pulsada = True
                    self.iniciar_esquiva(ahora)
                return
            if evento.key == pygame.K_o:
                self.objetos_abiertos = not self.objetos_abiertos
                return
            if evento.key == pygame.K_q:
                armas = self.jugador.inventario.armas
                if armas:
                    indice = next(
                        (
                            indice for indice, arma in enumerate(armas)
                            if arma is self.jugador.arma_equipada
                        ),
                        -1,
                    )
                    self.jugador.arma_equipada = armas[
                        (indice + 1) % len(armas)
                    ]
            if pygame.K_1 <= evento.key <= pygame.K_5:
                indice = evento.key - pygame.K_1
                armas = self.jugador.inventario.armas
                if indice < len(armas):
                    self.jugador.arma_equipada = armas[indice]

        if evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.ataque_mouse = False
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and self.resultado is None:
            accion, objeto = self.interfaz.manejar_clic(evento.pos)
            if accion == "atacar":
                self.ataque_mouse = True
            elif accion == "objetos":
                self.objetos_abiertos = not self.objetos_abiertos
                self.mensaje = (
                    "Elige un objeto de la lista."
                    if self.objetos_abiertos else "Inventario de combate cerrado."
                )
            elif accion == "escapar":
                self.resultado = "escape"
                return "continuar"
            elif accion == "arma":
                self.jugador.arma_equipada = objeto
            elif accion == "objeto":
                self.usar_objeto(objeto)
        return None

    def _resolver_derrota_enemigo(self):
        if self.recompensa_entregada or self.enemigo.recompensa_entregada:
            self.resultado = "victoria"
            return
        self.recompensa_entregada = True
        self.enemigo.recompensa_entregada = True
        self.resultado = "victoria"
        self.siguiente_ataque_jugador = 0
        if self.recompensas_habilitadas:
            self.jugador.sistema_niveles.agregar_experiencia(
                self.jugador, self.enemigo.experiencia, self.mensajes,
            )
            self.sistema_misiones.registrar_derrota(self.enemigo, self.mensajes)
            recompensa = self.enemigo.recompensa_objeto
            if recompensa is not None and self.jugador.inventario.agregar(recompensa):
                from objetos import registrar_desbloqueo

                registrar_desbloqueo(self.jugador, recompensa)
                self.mensajes.agregar(
                    f"Recompensa de jefe: {recompensa.nombre}."
                )
        if self.jugador.arma_equipada.nombre == "Pollo de Hule":
            self.mensaje = (
                "¡EL POLLO DE HULE ATACA! ¡CUAC! Enemigo derrotado."
                if self.recompensas_habilitadas else
                "¡EL POLLO DE HULE ATACA! ¡CUAC! Victoria de prueba, sin recompensas."
            )
        elif not self.recompensas_habilitadas:
            self.mensaje = "Victoria de prueba: no se entregan recompensas oficiales."
        else:
            self.mensaje = f"¡{self.enemigo.nombre} derrotado! +{self.enemigo.experiencia} EXP."

    def _combate_activo(self):
        return (
            self.resultado is None
            and self.jugador.vida > 0
            and not self.enemigo.derrotado
        )

    def _daño_base_arma(self, arma):
        daño = arma.damage
        if self.enemigo.mundo_id in (7, 8) and arma.nombre == "Pollo de Hule":
            mejor_daño_alternativo = max(
                (
                    otra.damage
                    for otra in self.jugador.inventario.armas
                    if otra is not arma
                ),
                default=0,
            )
            daño = max(arma.damage * 10, mejor_daño_alternativo + 1)
        return daño

    def _resolver_ataque(self, ahora, ataque_especial=None):
        if not self._combate_activo():
            return False
        arma = self.jugador.arma_equipada
        if arma.quantity <= 0 or arma.attack_cooldown <= 0:
            self.mensaje = "El arma equipada no puede atacar."
            return False

        multiplicador = (
            ataque_especial["multiplicador_daño"]
            if ataque_especial else 1
        )
        reliquia = self.jugador._reliquia()
        bono_danio = reliquia.bono_danio if reliquia else 0
        daño_base = (
            self._daño_base_arma(arma) * multiplicador
            * (1 + bono_danio)
        )
        self.ultima_ataque_critico = (
            random.random() < self.PROBABILIDAD_CRITICO
        )
        if self.ultima_ataque_critico:
            daño_base *= self.MULTIPLICADOR_CRITICO
        daño = self.enemigo.recibir_daño(max(0, int(round(daño_base))))
        self.siguiente_ataque_jugador = ahora + arma.attack_cooldown
        etiqueta_especial = (
            f"{ataque_especial['nombre']}: " if ataque_especial else ""
        )
        etiqueta_critico = " ¡CRÍTICO!" if self.ultima_ataque_critico else ""
        self.mensaje = f"{etiqueta_especial}{arma.nombre}: {daño} de daño.{etiqueta_critico}"
        if arma.nombre == "Pollo de Hule":
            self.mensaje = f"¡EL POLLO DE HULE ATACA! ¡CUAC! {daño} de daño.{etiqueta_critico}"
        if ataque_especial or self.ultima_ataque_critico:
            self.mensajes.agregar(self.mensaje)
        if self.enemigo.derrotado:
            self._resolver_derrota_enemigo()
            if ataque_especial or self.ultima_ataque_critico:
                self.mensaje = f"{etiqueta_especial}{arma.nombre}: {daño} de daño.{etiqueta_critico} Enemigo derrotado."
        return True

    def _atacar(self, ahora):
        return self._resolver_ataque(ahora)

    def usar_ataque_especial(self, identificador, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if not self._combate_activo():
            return False
        ataque = self.ATAQUES_ESPECIALES.get(identificador)
        if ataque is None:
            return False
        if ahora < self.recargas_especiales[identificador]:
            restante = (self.recargas_especiales[identificador] - ahora) / 1000
            self.mensaje = f"{ataque['nombre']} recarga en {restante:.1f} s."
            return False
        arma = self.jugador.arma_equipada
        if arma.quantity <= 0 or arma.attack_cooldown <= 0:
            self.mensaje = "El arma equipada no puede atacar."
            return False
        coste = ataque["coste_energia"]
        if self.jugador.energia < coste:
            self.mensaje = (
                f"Energía insuficiente para {ataque['nombre']} "
                f"({coste} necesaria)."
            )
            return False
        self.jugador.energia -= coste
        if not self._resolver_ataque(ahora, ataque):
            self.jugador.energia = min(
                self.jugador.energia_maxima, self.jugador.energia + coste,
            )
            return False
        self.recargas_especiales[identificador] = ahora + ataque["recarga_ms"]
        return True

    def iniciar_esquiva(self, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        if not self._combate_activo():
            return False
        if ahora < self.siguiente_esquiva:
            restante = (self.siguiente_esquiva - ahora) / 1000
            self.mensaje = f"Esquiva en recarga: {restante:.1f} s."
            return False
        self.esquiva_hasta = ahora + self.DURACION_ESQUIVA_MS
        self.siguiente_esquiva = ahora + self.RECARGA_ESQUIVA_MS
        self.mensaje = "¡Esquiva activa!"
        return True

    def _regenerar_energia(self, ahora):
        transcurrido = max(0, ahora - self._ultima_actualizacion_energia)
        self._ultima_actualizacion_energia = ahora
        self.jugador.energia = max(
            0, min(self.jugador.energia_maxima, int(self.jugador.energia)),
        )
        if self.jugador.energia >= self.jugador.energia_maxima:
            self._energia_regenerada = 0.0
            return
        self._energia_regenerada += (
            transcurrido * self.REGENERACION_ENERGIA_POR_SEGUNDO / 1000
        )
        ganada = int(self._energia_regenerada)
        if ganada:
            self.jugador.energia = min(
                self.jugador.energia_maxima, self.jugador.energia + ganada,
            )
            self._energia_regenerada -= ganada
            if self.jugador.energia >= self.jugador.energia_maxima:
                self._energia_regenerada = 0.0

    def _armadura_jugador(self):
        equipada = self.jugador.armadura_equipada
        return next(
            (
                objeto for objeto in self.jugador.inventario.armaduras
                if objeto.nombre == equipada and objeto.quantity > 0
            ),
            None,
        )

    def usar_objeto(self, objeto=None):
        if objeto is None:
            disponibles = [
                item for item in self.jugador.inventario.objetos
                if item.quantity > 0 and (item.healing > 0 or item.damage > 0)
            ]
            objeto = next(
                (item for item in disponibles
                 if item.healing > 0 and self.jugador.vida < self.jugador.vida_maxima),
                None,
            )
            if objeto is None:
                objeto = next((item for item in disponibles if item.damage > 0), None)
        if objeto is None:
            self.mensaje = "No tienes objetos utilizables."
            return False
        if objeto not in self.jugador.inventario.objetos:
            return False
        if objeto.usar(self.jugador, self.enemigo, self.mensajes):
            self.mensaje = f"Usaste {objeto.nombre}."
            if self.enemigo.derrotado:
                self._resolver_derrota_enemigo()
            return True
        self.mensaje = f"No puedes usar {objeto.nombre} ahora."
        return False

    def actualizar(self, ahora=None, teclas=None):
        if not self._combate_activo():
            return self.resultado
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        self._regenerar_energia(ahora)
        if teclas is None:
            teclas = pygame.key.get_pressed()
        ataque_presionado = self.ataque_mouse or teclas[pygame.K_SPACE]

        if ataque_presionado and ahora >= self.siguiente_ataque_jugador:
            self._atacar(ahora)
            if self.resultado is not None:
                return self.resultado

        if ahora >= self.siguiente_ataque_enemigo:
            daño_base = max(1, self.jugador.vida_maxima // 4)
            self.siguiente_ataque_enemigo = ahora + self.enemigo.intervalo_ataque
            if ahora < self.esquiva_hasta:
                self.mensaje = f"¡Esquivaste el ataque de {self.enemigo.nombre}!"
                self.mensajes.agregar(self.mensaje)
            else:
                armadura = self._armadura_jugador()
                escudo = self.jugador._equipo_actual(
                    "escudos", self.jugador.escudo_equipado,
                )
                reliquia = self.jugador._reliquia()
                defensa = min(
                    90,
                    (armadura.defense if armadura else 0)
                    + (escudo.defense if escudo else 0),
                )
                daño_enemigo = max(1, daño_base * (100 - defensa) // 100)
                reduccion = reliquia.bono_defensa if reliquia else 0
                daño_enemigo = max(
                    1, int(daño_enemigo * (1 - reduccion)),
                )
                self.jugador.vida = max(0, self.jugador.vida - daño_enemigo)
                mensaje_escudo = ""
                if (
                    escudo and escudo.probabilidad_reflejo
                    and random.random() < escudo.probabilidad_reflejo
                ):
                    daño_reflejado = max(1, daño_enemigo // 2)
                    self.enemigo.recibir_daño(daño_reflejado)
                    mensaje_escudo = (
                        f" ¡{escudo.nombre} refleja {daño_reflejado} de daño!"
                    )
                    if self.enemigo.derrotado:
                        self._resolver_derrota_enemigo()
                if (
                    self.resultado != "victoria"
                    and self.jugador.vida <= 0 and reliquia
                    and reliquia.revivir_combate
                    and not getattr(self, "_reliquia_revive_usada", False)
                ):
                    self._reliquia_revive_usada = True
                    self.jugador.vida = 1
                    mensaje_escudo += (
                        " ¡El Corazón de Fénix te devuelve a la lucha!"
                    )
                self.mensaje = (
                    f"{self.enemigo.nombre} te hace {daño_enemigo} de daño."
                    f"{mensaje_escudo}"
                )
                self.mensajes.agregar(self.mensaje)
                if self.jugador.vida <= 0 and self.resultado is None:
                    self.resultado = "derrota"
        return self.resultado

    def dibujar(self, ventana):
        ahora = pygame.time.get_ticks()
        ataque = self.ATAQUES_ESPECIALES["golpe_cargado"]
        recarga_especial = self.recargas_especiales["golpe_cargado"]
        if ahora < recarga_especial:
            estado_especial = (
                f"F {ataque['nombre']}: recarga "
                f"{(recarga_especial - ahora) / 1000:.1f} s | "
                f"Energía {self.jugador.energia}/{self.jugador.energia_maxima}"
            )
        elif self.jugador.energia < ataque["coste_energia"]:
            estado_especial = (
                f"F {ataque['nombre']}: falta energía | "
                f"{self.jugador.energia}/{self.jugador.energia_maxima}"
            )
        else:
            estado_especial = (
                f"F {ataque['nombre']}: listo "
                f"({ataque['coste_energia']} energía)"
            )
        if ahora < self.esquiva_hasta:
            estado_esquiva = (
                f"SHIFT Esquiva: activa "
                f"{(self.esquiva_hasta - ahora) / 1000:.1f} s"
            )
        elif ahora < self.siguiente_esquiva:
            estado_esquiva = (
                f"SHIFT Esquiva: recarga "
                f"{(self.siguiente_esquiva - ahora) / 1000:.1f} s"
            )
        else:
            estado_esquiva = "SHIFT Esquiva: lista"
        objetos = [
            objeto for objeto in self.jugador.inventario.objetos
            if not objeto.es_arma
            and objeto.quantity > 0
            and (objeto.healing > 0 or objeto.damage > 0)
        ]
        self.interfaz.dibujar(
            ventana,
            self.mensaje,
            self.resultado,
            objetos,
            self.jugador.inventario.armas,
            self.objetos_abiertos,
            daño_arma=self._daño_base_arma(self.jugador.arma_equipada),
            estado_especial=estado_especial,
            estado_esquiva=estado_esquiva,
        )
