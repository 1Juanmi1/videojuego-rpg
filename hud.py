import pygame

class HUD:
    def __init__(self, personaje, ancho_pantalla, alto_pantalla):
        self.personaje = personaje
        self.font = pygame.font.SysFont("Arial", 18)
        self.font_detalle = pygame.font.SysFont("Arial", 13)
        self.panel_width = 250
        self.ancho_pantalla = ancho_pantalla
        self.alto_pantalla = alto_pantalla
        self.inventario_abierto = False
        self.inventario_offset = 0
        self.equipo_abierto = False
        self.equipo_pestana = "Equipo"
        self.equipo_seleccion = 0
        self._boton_equipo = None
        self._botones_pestana = []
        self._filas_equipo = []
        self._objetos_equipo_visibles = []

    def desplazar_inventario(self, cantidad):
        self.inventario_offset = max(0, self.inventario_offset + cantidad)

    def dibujar(self, ventana):
        # Panel negro lateral
        hud_rect = pygame.Rect(self.ancho_pantalla - self.panel_width, 0, self.panel_width, self.alto_pantalla)
        pygame.draw.rect(ventana, (0,0,0), hud_rect)

        base_x = self.ancho_pantalla - self.panel_width + 20
        barra_ancho = self.panel_width - 40

        self._barra(
            ventana, (base_x, 20, barra_ancho, 18), self.personaje.vida,
            self.personaje.vida_maxima, (0, 210, 75), (200, 35, 35),
        )
        self._barra(
            ventana, (base_x, 48, barra_ancho, 14), self.personaje.energia,
            self.personaje.energia_maxima, (50, 100, 235), (35, 35, 45),
        )

        texto = self.font.render(
            f"{self.personaje.nombre}  |  Nivel {self.personaje.nivel}",
            True, (255, 255, 255),
        )
        ventana.blit(texto, (base_x, 72))
        exp_texto = self.font_detalle.render(
            f"EXP: {self.personaje.experiencia} / {self.personaje.experiencia_necesaria}",
            True, (230, 230, 230),
        )
        ventana.blit(exp_texto, (base_x, 98))
        self._barra(
            ventana, (base_x, 118, barra_ancho, 10),
            self.personaje.experiencia, self.personaje.experiencia_necesaria,
            (190, 95, 230), (45, 40, 55),
        )

        objetos = self.personaje.inventario.objetos
        arma = self.personaje.arma_equipada
        armadura = next(
            (
                objeto for objeto in self.personaje.inventario.armaduras
                if objeto.nombre == self.personaje.armadura_equipada
            ),
            None,
        )
        nombre_arma = arma.nombre if arma else "Ninguna"
        if len(nombre_arma) > 23:
            nombre_arma = nombre_arma[:20] + "..."
        ventana.blit(
            self.font_detalle.render(
                f"Arma: {nombre_arma}", True, (225, 215, 175),
            ),
            (base_x, 140),
        )
        nombre_armadura = armadura.nombre if armadura else "Ninguna"
        if len(nombre_armadura) > 18:
            nombre_armadura = nombre_armadura[:15] + "..."
        defensa = f" DEF {armadura.defense}%" if armadura else ""
        ventana.blit(
            self.font_detalle.render(
                f"Armadura: {nombre_armadura}{defensa}",
                True, (190, 205, 225),
            ),
            (base_x, 157),
        )
        self._dibujar_resumen_equipo(ventana, base_x)
        titulo = "Inventario (I)" if not self.inventario_abierto else "Inventario"
        inv_texto = self.font.render(
            f"{titulo}: {len(objetos)}", True, (255, 255, 255),
        )
        ventana.blit(inv_texto, (base_x, 223))

        alto_fila = 56
        visibles = max(1, (self.alto_pantalla - 288) // alto_fila)
        max_offset = max(0, len(objetos) - visibles)
        self.inventario_offset = min(self.inventario_offset, max_offset)
        cantidad = visibles if self.inventario_abierto else min(4, visibles)
        for indice, objeto in enumerate(
            objetos[self.inventario_offset:self.inventario_offset + cantidad]
        ):
            etiqueta = objeto.nombre
            if len(etiqueta) > 24:
                etiqueta = etiqueta[:21] + "..."
            categorias = {
                "arma": "ARMA",
                "special": "ARMA",
                "armadura": "ARMADURA",
                "curativo": "POCIÓN",
                "bomba": "BOMBA",
                "recurso": "RECURSO",
                "mision": "MISIÓN",
                "cómico": "OBJETO",
                "comico": "OBJETO",
            }
            categoria = categorias.get(objeto.tipo, "OBJETO")
            item_texto = self.font_detalle.render(
                f"[{categoria}] {etiqueta} x{objeto.quantity}",
                True, (220, 220, 220),
            )
            item_y = 252 + indice * alto_fila
            ventana.blit(item_texto, (base_x, item_y))
            detalles = f"Tipo: {objeto.tipo}"
            if objeto.es_arma:
                detalles += (
                    f"  Daño {objeto.damage}  "
                    f"{objeto.attacks_per_second:.1f}/s"
                )
            elif objeto.healing:
                detalles += f"  Cura {objeto.healing} HP"
            elif objeto.damage:
                detalles += f"  Daño {objeto.damage}"
            if objeto.es_armadura:
                detalles += f"  Defensa {objeto.defense}%"
            ventana.blit(
                self.font_detalle.render(detalles, True, (160, 170, 185)),
                (base_x + 6, item_y + 17),
            )
            descripcion = objeto.descripcion
            if len(descripcion) > 31:
                descripcion = descripcion[:28] + "..."
            if descripcion:
                ventana.blit(
                    self.font_detalle.render(
                        descripcion, True, (135, 145, 160),
                    ),
                    (base_x + 6, item_y + 33),
                )

        if self.inventario_abierto:
            instrucciones = "K: cambiar armadura"
            if len(objetos) > visibles:
                instrucciones = "↑/↓: recorrer | " + instrucciones
            ayuda = self.font_detalle.render(
                instrucciones,
                True, (180, 180, 180),
            )
            ventana.blit(ayuda, (base_x, self.alto_pantalla - 22))

        self._boton_equipo = pygame.Rect(
            base_x, self.alto_pantalla - 54, barra_ancho, 34,
        )
        pygame.draw.rect(
            ventana, (102, 79, 43), self._boton_equipo, border_radius=6,
        )
        pygame.draw.rect(
            ventana, (228, 194, 112), self._boton_equipo, 2, border_radius=6,
        )
        etiqueta_equipo = self.font_detalle.render(
            "EQUIPO  [G]", True, (255, 245, 218),
        )
        ventana.blit(
            etiqueta_equipo,
            etiqueta_equipo.get_rect(center=self._boton_equipo.center),
        )

    def _dibujar_resumen_equipo(self, ventana, base_x):
        filas = (
            ("Botas", self.personaje.botas_equipadas),
            ("Escudo", self.personaje.escudo_equipado),
            ("Reliquia", self.personaje.reliquia_equipada),
        )
        for indice, (ranura, nombre) in enumerate(filas):
            y = 178 + indice * 16
            texto_nombre = nombre or "Ninguno"
            if len(texto_nombre) > 24:
                texto_nombre = texto_nombre[:21] + "..."
            color = (255, 224, 145) if nombre and ranura == "Reliquia" \
                else (185, 210, 230)
            x_texto = base_x
            if ranura == "Reliquia" and nombre:
                objeto = self.personaje._reliquia()
                if objeto:
                    ventana.blit(
                        pygame.transform.scale(objeto.sprite, (14, 14)),
                        (base_x, y),
                    )
                    x_texto += 19
            ventana.blit(
                self.font_detalle.render(
                    f"{ranura}: {texto_nombre}", True, color,
                ),
                (x_texto, y),
            )

    def dibujar_equipo(self, ventana, personaje):
        oscurecer = pygame.Surface(ventana.get_size(), pygame.SRCALPHA)
        oscurecer.fill((5, 8, 16, 190))
        ventana.blit(oscurecer, (0, 0))
        panel = pygame.Rect(110, 90, ventana.get_width() - 220, 570)
        pygame.draw.rect(ventana, (28, 34, 47), panel, border_radius=14)
        pygame.draw.rect(ventana, (225, 190, 115), panel, 3, border_radius=14)
        titulo = self.font.render("EQUIPAMIENTO", True, (255, 235, 184))
        ventana.blit(titulo, (panel.x + 24, panel.y + 18))
        ayuda = self.font_detalle.render(
            "Clic para equipar | 1-5 cambiar sección | ESC cerrar",
            True, (190, 200, 218),
        )
        ventana.blit(ayuda, (panel.x + 24, panel.bottom - 27))

        pestanas = ("Equipo", "Armaduras", "Botas", "Escudos", "Reliquias")
        self._botones_pestana.clear()
        ancho_pestana = (panel.width - 48 - 32) // len(pestanas)
        for indice, pestana in enumerate(pestanas):
            rect = pygame.Rect(
                panel.x + 24 + indice * (ancho_pestana + 8),
                panel.y + 58, ancho_pestana, 36,
            )
            activa = pestana == self.equipo_pestana
            pygame.draw.rect(
                ventana, (115, 85, 45) if activa else (48, 56, 71),
                rect, border_radius=6,
            )
            pygame.draw.rect(
                ventana, (226, 197, 128), rect, 1, border_radius=6,
            )
            texto = self.font_detalle.render(
                pestana.upper(), True, (255, 255, 255),
            )
            ventana.blit(texto, texto.get_rect(center=rect.center))
            self._botones_pestana.append((rect, pestana))

        self._filas_equipo.clear()
        self._objetos_equipo_visibles = []
        if self.equipo_pestana == "Equipo":
            equipo_actual = (
                ("Armadura", personaje.armadura_equipada),
                ("Botas", personaje.botas_equipadas),
                ("Escudo", personaje.escudo_equipado),
                ("Reliquia", personaje.reliquia_equipada),
            )
            for indice, (ranura, nombre) in enumerate(equipo_actual):
                y = panel.y + 128 + indice * 72
                color = (247, 215, 137) if nombre else (196, 204, 216)
                titulo_ranura = self.font.render(
                    f"{ranura}: {nombre or 'Ninguno'}", True, color,
                )
                ventana.blit(titulo_ranura, (panel.x + 38, y))
                objeto = next(
                    (
                        item for item in personaje.inventario.objetos
                        if item.nombre == nombre
                    ),
                    None,
                )
                if objeto and objeto.descripcion:
                    ventana.blit(
                        self.font_detalle.render(
                            objeto.descripcion[:85], True,
                            (175, 185, 200),
                        ),
                        (panel.x + 54, y + 31),
                    )
            return

        tipo_por_pestana = {
            "Armaduras": "armadura",
            "Botas": "botas",
            "Escudos": "escudo",
            "Reliquias": "reliquia",
        }
        tipo = tipo_por_pestana[self.equipo_pestana]
        objetos = [
            objeto for objeto in personaje.inventario.objetos
            if objeto.tipo == tipo and objeto.quantity > 0
        ]
        visibles = max(1, (panel.height - 184) // 52)
        inicio = max(0, min(
            self.equipo_seleccion - visibles + 1,
            max(0, len(objetos) - visibles),
        ))
        self.equipo_seleccion = min(
            self.equipo_seleccion, max(0, len(objetos) - 1),
        )
        self._objetos_equipo_visibles = objetos
        colores = {
            "Común": (205, 210, 220),
            "Rara": (120, 205, 255),
            "Épica": (190, 135, 255),
            "Legendaria": (255, 190, 72),
            "Mítica": (255, 120, 115),
        }
        for indice_visible, indice in enumerate(
            range(inicio, min(len(objetos), inicio + visibles)),
        ):
            objeto = objetos[indice]
            y = panel.y + 112 + indice_visible * 52
            rect = pygame.Rect(panel.x + 24, y, panel.width - 48, 46)
            equipado = objeto.nombre in (
                personaje.armadura_equipada,
                personaje.botas_equipadas,
                personaje.escudo_equipado,
                personaje.reliquia_equipada,
            )
            pygame.draw.rect(
                ventana, (69, 76, 88) if equipado else (39, 46, 61),
                rect, border_radius=5,
            )
            pygame.draw.rect(
                ventana, (223, 191, 123) if equipado else (82, 91, 106),
                rect, 2 if equipado else 1, border_radius=5,
            )
            ventana.blit(objeto.sprite, (rect.x + 8, rect.y + 8))
            color = colores.get(objeto.rareza, (220, 220, 220))
            linea = (
                f"{objeto.nombre}  [{objeto.rareza}]"
                + ("  · EQUIPADO" if equipado else "")
            )
            ventana.blit(
                self.font_detalle.render(linea, True, color),
                (rect.x + 48, rect.y + 4),
            )
            detalle = objeto.descripcion
            if objeto.es_armadura or objeto.es_escudo:
                detalle = f"Defensa {objeto.defense}  |  {detalle}"
            elif objeto.es_botas:
                detalle = f"Velocidad +{objeto.bono_velocidad:.0%}  |  {detalle}"
            ventana.blit(
                self.font_detalle.render(detalle[:95], True, (190, 198, 210)),
                (rect.x + 48, rect.y + 24),
            )
            self._filas_equipo.append((rect, objeto))

    def manejar_clic_equipo(self, posicion, personaje):
        if not self.equipo_abierto:
            if self._boton_equipo and self._boton_equipo.collidepoint(posicion):
                self.equipo_abierto = True
                return "abrir", None
            return None
        for rect, pestana in self._botones_pestana:
            if rect.collidepoint(posicion):
                self.equipo_pestana = pestana
                self.equipo_seleccion = 0
                return "pestana", None
        for rect, objeto in self._filas_equipo:
            if rect.collidepoint(posicion):
                if personaje.equipar(objeto.tipo, objeto):
                    return "equipar", objeto
        return None

    @staticmethod
    def _barra(ventana, rect, valor, maximo, color, fondo):
        pygame.draw.rect(ventana, fondo, rect, border_radius=5)
        fraccion = max(0, min(1, valor / max(1, maximo)))
        if fraccion:
            relleno = pygame.Rect(rect[0], rect[1], int(rect[2] * fraccion), rect[3])
            pygame.draw.rect(ventana, color, relleno, border_radius=5)

    def dibujar_minimapa(self, ventana, mapa):
        mini_w, mini_h = 200, 200
        escala_x = mini_w / mapa.ancho
        escala_y = mini_h / mapa.alto

        base_x = self.ancho_pantalla - self.panel_width + 25
        base_y = self.alto_pantalla - mini_h - 25
        pygame.draw.rect(ventana, (30,30,30), (base_x, base_y, mini_w, mini_h))

        # Jugador
        px = int(self.personaje.x / 40 * escala_x)
        py = int(self.personaje.y / 40 * escala_y)
        pygame.draw.circle(ventana, (255,255,0), (base_x+px, base_y+py), 3)

        # NPCs
        for npc in mapa.npcs:
            nx = int(npc.x / 40 * escala_x)
            ny = int(npc.y / 40 * escala_y)
            pygame.draw.circle(ventana, (255,0,0), (base_x+nx, base_y+ny), 2)

        # Objetos
        for obj in mapa.objetos:
            ox = int(obj.x / 40 * escala_x)
            oy = int(obj.y / 40 * escala_y)
            pygame.draw.circle(ventana, (0,0,255), (base_x+ox, base_y+oy), 2)

    def dibujar_diario(self, ventana, sistema_misiones, mundos):
        mapas = tuple(
            mapa for mundo_id, mapa in mundos.mundos.items()
            if mundo_id <= 6
        )
        misiones = [
            mision for mision in sistema_misiones.misiones.values()
            if mision.mundo_id in (3, 4, 5, 6)
        ]
        misiones_completadas = sum(mision.completada for mision in misiones)
        cofres_abiertos = sum(
            sum(
                cofre.abierto for cofre in mapa.cofres
                if cofre.cuenta_progreso
            )
            for mapa in mapas
        )
        secretos = sum(
            bool(mapa.elemento_secreto and mapa.elemento_secreto.recompensado)
            for mundo_id, mapa in mundos.mundos.items()
            if mundo_id in (2, 3, 4, 5, 6)
        )
        enemigos = sum(
            sum(enemigo.derrotado for enemigo in mapa.enemigos)
            for mapa in mapas
        )
        npc_conocidos_oficiales = sum(
            identificador.split(":", 1)[0] in {"1", "2", "3", "4", "5", "6"}
            for identificador in sistema_misiones.npcs_conocidos
        )
        total_progreso = getattr(
            sistema_misiones, "progreso_porcentaje", 0,
        )
        panel = pygame.Rect(90, 80, min(690, ventana.get_width() - 180), 410)
        overlay = pygame.Surface(ventana.get_size(), pygame.SRCALPHA)
        overlay.fill((5, 7, 15, 190))
        ventana.blit(overlay, (0, 0))
        pygame.draw.rect(ventana, (22, 29, 38), panel, border_radius=12)
        pygame.draw.rect(ventana, (220, 190, 110), panel, 2, border_radius=12)
        lineas = (
            ("DIARIO DEL EXPLORADOR", (250, 220, 145)),
            (f"Mundos oficiales: {len(mundos.mundos_visitados & {1, 2, 3, 4, 5, 6})}/6", (245, 245, 245)),
            (f"Progreso oficial: {total_progreso:.1f}%", (245, 245, 245)),
            (f"Misiones completadas: {misiones_completadas}/80", (245, 245, 245)),
            (f"NPC conocidos: {npc_conocidos_oficiales}/48", (245, 245, 245)),
            (f"Cofres abiertos: {cofres_abiertos}/26", (245, 245, 245)),
            (f"Secretos oficiales: {secretos}/5", (245, 245, 245)),
            (f"Enemigos derrotados: {enemigos}", (245, 245, 245)),
            (f"Exploración: {total_progreso:.0f}%", (245, 245, 245)),
            ("Pulsa J para cerrar", (190, 195, 205)),
        )
        for indice, (texto, color) in enumerate(lineas):
            render = self.font.render(texto, True, color)
            ventana.blit(render, (panel.x + 32, panel.y + 26 + indice * 40))
