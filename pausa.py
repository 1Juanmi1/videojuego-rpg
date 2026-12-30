"""Menú de pausa."""
import pygame

import ajustes_usuario
import sonidos

OPCIONES = ("Continuar", "Música", "Efectos", "Guardar partida", "Guardar y salir")


class MenuPausa:
    def __init__(self, juego):
        self.juego = juego
        self.abierto = False
        self.indice = 0
        self.font = pygame.font.SysFont("Arial", 24)
        self.font_titulo = pygame.font.SysFont("Arial", 36, bold=True)
        self.ajustes = ajustes_usuario.cargar()
        self._aplicar()

    def _aplicar(self):
        sonidos.volumen = self.ajustes["efectos"]
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.ajustes["musica"])

    def abrir(self):
        self.abierto, self.indice = True, 0
        sonidos.reproducir("menu")

    def procesar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_ESCAPE:
            self.abierto = False
        elif evento.key in (pygame.K_UP, pygame.K_w):
            self.indice = (self.indice - 1) % len(OPCIONES)
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.indice = (self.indice + 1) % len(OPCIONES)
        elif evento.key in (pygame.K_LEFT, pygame.K_a):
            self._cambiar_volumen(-0.1)
        elif evento.key in (pygame.K_RIGHT, pygame.K_d):
            self._cambiar_volumen(0.1)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e):
            self._elegir(OPCIONES[self.indice])

    def _cambiar_volumen(self, paso):
        clave = {"Música": "musica", "Efectos": "efectos"}.get(OPCIONES[self.indice])
        if clave is None:
            return
        self.ajustes[clave] = round(max(0.0, min(1.0, self.ajustes[clave] + paso)), 1)
        self._aplicar()
        ajustes_usuario.guardar(self.ajustes)
        sonidos.reproducir("menu")

    def _elegir(self, opcion):
        if opcion == "Continuar":
            self.abierto = False
        elif opcion == "Guardar partida":
            self.abierto = False
            self.juego.guardar_partida()
        elif opcion == "Guardar y salir":
            self.juego.salir = True

    def dibujar(self, ventana):
        velo = pygame.Surface(ventana.get_size(), pygame.SRCALPHA)
        velo.fill((5, 8, 16, 190))
        ventana.blit(velo, (0, 0))
        panel = pygame.Rect(0, 0, 440, 380)
        panel.center = ventana.get_rect().center
        pygame.draw.rect(ventana, (28, 34, 47), panel, border_radius=14)
        pygame.draw.rect(ventana, (225, 190, 115), panel, 3, border_radius=14)
        titulo = self.font_titulo.render("PAUSA", True, (255, 235, 184))
        ventana.blit(titulo, titulo.get_rect(center=(panel.centerx, panel.y + 46)))
        for i, opcion in enumerate(OPCIONES):
            texto = opcion
            if opcion in ("Música", "Efectos"):
                valor = self.ajustes["musica" if opcion == "Música" else "efectos"]
                texto = f"{opcion}:  < {round(valor * 100)} % >"
            color = (255, 224, 145) if i == self.indice else (200, 208, 222)
            linea = self.font.render(texto, True, color)
            rect = linea.get_rect(center=(panel.centerx, panel.y + 120 + i * 50))
            if i == self.indice:
                pygame.draw.rect(ventana, (69, 76, 100), rect.inflate(30, 10), border_radius=8)
            ventana.blit(linea, rect)
