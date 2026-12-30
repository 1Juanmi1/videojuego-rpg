"""Casas y salones de los castillos."""
import pygame
from ajustesjuego import TILE_SIZE
import sonidos
from objetos import Objeto


class Interiores:
    def _casa_cercana(self):
        rect_jugador = pygame.Rect(
            self.jugador.x, self.jugador.y,
            self.jugador.ancho, self.jugador.alto,
        )
        for casa_x, casa_y in self.mapa.house_anchors:
            entrada = pygame.Rect(
                casa_x * TILE_SIZE + 2 * TILE_SIZE - 12,
                (casa_y + 4) * TILE_SIZE - 16,
                24, 20,
            )
            if rect_jugador.inflate(TILE_SIZE, TILE_SIZE).colliderect(entrada):
                return casa_x, casa_y
        return None

    def _entrar_casa(self, casa):
        self.casa_actual = casa
        sala = self._rect_sala_casa()
        self.posicion_jugador_casa = (
            sala.centerx - self.jugador.ancho // 2,
            sala.bottom - TILE_SIZE * 2,
        )
        self.en_casa = True

    def _interactuar_casa(self):
        entidades = self.mapa.entidades_casa.get(self.casa_actual, {})
        npc = entidades.get("npc")
        cofre = entidades.get("cofre")
        if npc is None and cofre is None:
            self.mensajes.agregar("Esta casa está vacía.")
            return

        sala = self._rect_sala_casa()
        posiciones = {
            "npc": (sala.left + 116, sala.centery - TILE_SIZE // 2),
            "cofre": (sala.right - 116 - TILE_SIZE, sala.bottom - 144),
        }
        posicion_jugador = (self.jugador.x, self.jugador.y)
        entidades_guardadas = []
        try:
            self.jugador.x, self.jugador.y = self.posicion_jugador_casa
            for entidad, clave in ((npc, "npc"), (cofre, "cofre")):
                if entidad is None:
                    continue
                entidades_guardadas.append(
                    (entidad, entidad.x, entidad.y, entidad.oculto),
                )
                entidad.x, entidad.y = posiciones[clave]
                entidad.oculto = False
            self.jugador.interactuar(
                [npc] if npc is not None else [],
                [cofre] if cofre is not None else [],
                self.mensajes, self.sistema_misiones,
            )
        finally:
            self.jugador.x, self.jugador.y = posicion_jugador
            for entidad, x, y, oculto in entidades_guardadas:
                entidad.x, entidad.y, entidad.oculto = x, y, oculto

    def _salir_casa(self):
        if not self.en_casa:
            return False
        self.en_casa = False
        self.casa_actual = None
        self.posicion_jugador_casa = None
        return True

    def _rect_sala_casa(self):
        ancho, alto = self.ventana.get_size()
        return pygame.Rect(64, 72, max(1, ancho - 128), max(1, alto - 144))

    def _actualizar_casa(self):
        if self.posicion_jugador_casa is None:
            return
        x, y = self.posicion_jugador_casa
        velocidad = self.jugador.velocidad
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_w]:
            y -= velocidad
        if teclas[pygame.K_s]:
            y += velocidad
        if teclas[pygame.K_a]:
            x -= velocidad
        if teclas[pygame.K_d]:
            x += velocidad
        sala = self._rect_sala_casa()
        self.posicion_jugador_casa = (
            max(sala.left + 12, min(sala.right - self.jugador.ancho - 12, x)),
            max(sala.top + 64, min(sala.bottom - self.jugador.alto - 12, y)),
        )

    def _dibujar_casa(self):
        sala = self._rect_sala_casa()
        self.ventana.fill((30, 27, 25))
        pygame.draw.rect(self.ventana, (94, 61, 43), sala)
        piso = sala.inflate(-24, -72)
        pygame.draw.rect(self.ventana, (137, 99, 63), piso)
        pygame.draw.rect(self.ventana, (45, 34, 29), sala, 8)

        for y in range(piso.top + 18, piso.bottom, 32):
            pygame.draw.line(
                self.ventana, (119, 83, 55),
                (piso.left, y), (piso.right, y), 2,
            )
        ventana = pygame.Rect(sala.left + 36, sala.top + 24, 76, 58)
        pygame.draw.rect(self.ventana, (49, 85, 96), ventana)
        pygame.draw.rect(self.ventana, (177, 128, 76), ventana, 6)
        pygame.draw.line(
            self.ventana, (177, 128, 76),
            (ventana.centerx, ventana.top),
            (ventana.centerx, ventana.bottom), 4,
        )
        pygame.draw.line(
            self.ventana, (177, 128, 76),
            (ventana.left, ventana.centery),
            (ventana.right, ventana.centery), 4,
        )

        cama = pygame.Rect(sala.left + 42, sala.bottom - 190, 132, 78)
        pygame.draw.rect(self.ventana, (87, 53, 42), cama)
        pygame.draw.rect(self.ventana, (191, 178, 147), cama.inflate(-12, -16))
        mesa = pygame.Rect(sala.right - 190, sala.bottom - 160, 126, 66)
        pygame.draw.rect(self.ventana, (90, 56, 37), mesa)
        pygame.draw.rect(self.ventana, (161, 111, 67), mesa, 5)
        puerta = pygame.Rect(sala.centerx - 24, sala.bottom - 34, 48, 34)
        pygame.draw.rect(self.ventana, (67, 43, 32), puerta)
        pygame.draw.circle(
            self.ventana, (220, 180, 94),
            (puerta.right - 8, puerta.centery), 3,
        )

        titulo = self.font_nombre_texto.render("Casa", True, (245, 224, 173))
        self.ventana.blit(titulo, titulo.get_rect(midtop=(sala.centerx, 18)))
        entidades = self.mapa.entidades_casa.get(self.casa_actual, {})
        npc = entidades.get("npc")
        cofre = entidades.get("cofre")
        if npc is not None:
            posicion_npc = (sala.left + 116, sala.centery - TILE_SIZE // 2)
            self.ventana.blit(npc.sprite, posicion_npc)
            etiqueta = self.font_controles.render(
                npc.nombre, True, (255, 242, 205),
            )
            self.ventana.blit(
                etiqueta,
                etiqueta.get_rect(midbottom=(posicion_npc[0] + TILE_SIZE // 2,
                                             posicion_npc[1] - 4)),
            )
        if cofre is not None:
            posicion_cofre = (sala.right - 116 - TILE_SIZE, sala.bottom - 144)
            sprite = cofre.sprite_abierto if cofre.abierto else cofre.sprite
            self.ventana.blit(sprite, posicion_cofre)
        controles = self.font_controles.render(
            "WASD: caminar   E: interactuar   ESC: salir",
            True, (255, 255, 255),
        )
        self.ventana.blit(
            controles,
            controles.get_rect(midbottom=(sala.centerx, self.ventana.get_height() - 14)),
        )
        if self.posicion_jugador_casa is not None:
            self.ventana.blit(self.jugador.sprite, self.posicion_jugador_casa)

    def _entrar_sala_castillo(self):
        if self.en_sala_castillo or self.mapa.mundo_id not in range(1, 7):
            return False
        self.posicion_regreso_castillo = (self.jugador.x, self.jugador.y)
        self.en_sala_castillo = True
        self.jugador.x = self.ventana.get_width() // 2 - self.jugador.ancho // 2
        self.jugador.y = self.ventana.get_height() - 150
        self.mensajes.agregar(f"Entraste al castillo de {self.mapa.nombre}.")
        self.guardar_partida(mostrar=False)
        return True

    def _salir_sala_castillo(self):
        if not self.en_sala_castillo:
            return False
        self.en_sala_castillo = False
        if self.mapa.castillo is not None:
            self.mapa.castillo.bloquear()
        if self.posicion_regreso_castillo is not None:
            self.jugador.x, self.jugador.y = self.posicion_regreso_castillo
            self.jugador.spawn_x, self.jugador.spawn_y = (
                self.posicion_regreso_castillo
            )
        self.posicion_regreso_castillo = None
        self.mensajes.agregar("Saliste del castillo.")
        self.guardar_partida(mostrar=False)
        return True

    def _actualizar_sala_castillo(self):
        teclas = pygame.key.get_pressed()
        velocidad = self.jugador.velocidad
        if teclas[pygame.K_w]:
            self.jugador.y -= velocidad
        if teclas[pygame.K_s]:
            self.jugador.y += velocidad
        if teclas[pygame.K_a]:
            self.jugador.x -= velocidad
        if teclas[pygame.K_d]:
            self.jugador.x += velocidad
        self.jugador.x = max(
            54,
            min(
                self.ventana.get_width() - self.jugador.ancho - 54,
                self.jugador.x,
            ),
        )
        self.jugador.y = max(
            74,
            min(self.ventana.get_height() - self.jugador.alto - 72, self.jugador.y),
        )

    def _dibujar_sala_castillo(self):
        ancho, alto = self.ventana.get_size()
        self.ventana.fill((24, 23, 35))
        pygame.draw.rect(
            self.ventana, (58, 54, 67),
            pygame.Rect(40, 40, ancho - 80, alto - 80),
        )
        pygame.draw.rect(
            self.ventana, (30, 29, 41),
            pygame.Rect(66, 66, ancho - 132, alto - 132),
        )
        for y in range(82, alto - 62, 48):
            pygame.draw.line(
                self.ventana, (67, 63, 77), (68, y), (ancho - 68, y), 2,
            )
        for x in range(90, ancho - 70, 72):
            pygame.draw.line(
                self.ventana, (49, 47, 61), (x, 68), (x, alto - 66), 2,
            )
        alfombra = pygame.Rect(ancho // 2 - 70, 205, 140, alto - 300)
        pygame.draw.rect(self.ventana, (104, 35, 51), alfombra)
        pygame.draw.rect(self.ventana, (205, 164, 91), alfombra, 4)
        for y in range(alfombra.top + 18, alfombra.bottom - 8, 32):
            pygame.draw.line(
                self.ventana, (158, 79, 68),
                (alfombra.left + 10, y), (alfombra.right - 10, y), 2,
            )
        for x in (112, ancho - 132):
            pygame.draw.polygon(
                self.ventana, (144, 42, 55),
                ((x, 115), (x + 42, 115), (x + 21, 171)),
            )
            pygame.draw.polygon(
                self.ventana, (224, 191, 112),
                ((x + 21, 123), (x + 30, 136), (x + 21, 150), (x + 12, 136)),
            )
        for x in (92, ancho - 92):
            pygame.draw.circle(self.ventana, (235, 158, 70), (x, 184), 9)
            pygame.draw.circle(self.ventana, (255, 220, 122), (x, 184), 4)
        pygame.draw.rect(
            self.ventana, (111, 78, 68),
            pygame.Rect(ancho // 2 - 48, 94, 96, 118),
            border_radius=28,
        )
        pygame.draw.rect(
            self.ventana, (201, 173, 116),
            pygame.Rect(ancho // 2 - 48, 94, 96, 118), 3,
            border_radius=28,
        )
        pygame.draw.rect(
            self.ventana, (83, 67, 61),
            pygame.Rect(ancho // 2 - 21, 145, 42, 67),
        )
        titulo = self.font_nombre_texto.render(
            f"Salón del castillo — {self.mapa.nombre}",
            True, (245, 224, 173),
        )
        self.ventana.blit(
            titulo,
            titulo.get_rect(center=(ancho // 2, 30)),
        )
        self._dibujar_tesoro_sala()
        self.jugador.dibujar(self.ventana)
        controles = self.font_controles.render(
            "WASD: caminar   E: abrir tesoro / salir   ESC: salir",
            True, (255, 255, 255),
        )
        self.ventana.blit(
            controles,
            controles.get_rect(midbottom=(ancho // 2, alto - 18)),
        )

    def _rect_tesoro_sala(self):
        return pygame.Rect(
            self.ventana.get_width() // 2 - 24, 250, 48, 36,
        )

    def _cerca_tesoro_sala(self):
        rect = pygame.Rect(
            self.jugador.x, self.jugador.y, self.jugador.ancho, self.jugador.alto,
        )
        return (
            self.mapa.mundo_id not in self.salas_reclamadas
            and rect.inflate(TILE_SIZE, TILE_SIZE).colliderect(self._rect_tesoro_sala())
        )

    def _reclamar_tesoro_sala(self):
        mundo = self.mapa.mundo_id
        self.salas_reclamadas.add(mundo)
        sonidos.reproducir("cofre")
        self.jugador.inventario.agregar(Objeto(
            -1, -1, "Bayas curativas", "curativo", archivo_sprite="berries.png",
            healing=3, quantity=5, descripcion="Recupera 3 HP.",
        ))
        self.jugador.inventario.agregar(Objeto(
            -1, -1, "Bomba", "bomba", damage=2, quantity=3,
            descripcion="Inflige 2 de daño en combate.",
        ))
        self.mensajes.agregar("Tesoro del castillo: 5 bayas y 3 bombas.")
        self.jugador.sistema_niveles.agregar_experiencia(
            self.jugador, 60 * mundo, self.mensajes,
        )
        self.guardar_partida(mostrar=False)

    def _dibujar_tesoro_sala(self):
        rect = self._rect_tesoro_sala()
        abierto = self.mapa.mundo_id in self.salas_reclamadas
        pygame.draw.rect(self.ventana, (122, 80, 42), rect, border_radius=6)
        pygame.draw.rect(self.ventana, (230, 190, 100), rect, 3, border_radius=6)
        if abierto:
            pygame.draw.rect(self.ventana, (30, 20, 16), rect.inflate(-12, -20))
        else:
            pygame.draw.circle(self.ventana, (255, 224, 145), rect.center, 5)
