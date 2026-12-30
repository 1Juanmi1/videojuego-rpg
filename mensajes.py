import pygame


class Mensajes:
    def __init__(self):
        self.lista = []
        self.font = pygame.font.SysFont("Arial", 20)
        self.font_ayuda = pygame.font.SysFont("Arial", 15)
        self.max_mensajes = 3
        self.pagina = 0
        self._creados = []
        self.duracion_ms = 8000

    def agregar(self, texto):
        self.lista.append(str(texto))
        self._creados.append(pygame.time.get_ticks())
        if len(self.lista) > 50:
            self.lista.pop(0)
            self._creados.pop(0)

    def limpiar(self):
        self.lista.clear()
        self._creados.clear()
        self.pagina = 0

    def actualizar(self, ahora=None):
        ahora = pygame.time.get_ticks() if ahora is None else ahora
        while self._creados and ahora - self._creados[0] >= self.duracion_ms:
            self._creados.pop(0)
            self.lista.pop(0)
            self.pagina = 0

    def avanzar(self):
        if not self.lista:
            return
        if len(self.lista) > 1:
            self.lista.pop(0)
            self._creados.pop(0)
            self.pagina = 0
            return
        lineas = self._ajustar_lineas(self.lista[0], 680)
        paginas = max(1, (len(lineas) + self.max_mensajes - 1) // self.max_mensajes)
        if self.pagina + 1 < paginas:
            self.pagina += 1
        else:
            self.lista.pop(0)
            self._creados.pop(0)
            self.pagina = 0

    def _ajustar_lineas(self, texto, ancho):
        lineas = []
        linea = ""
        for palabra in texto.split():
            propuesta = f"{linea} {palabra}".strip()
            if linea and self.font.size(propuesta)[0] > ancho:
                lineas.append(linea)
                linea = palabra
            else:
                linea = propuesta
        if linea:
            lineas.append(linea)
        return lineas or [""]

    def dibujar(self, ventana):
        if not self.lista:
            return

        ancho = min(ventana.get_width() - 270, 720)
        if ancho <= 0:
            return
        margen = 18
        if len(self.lista) > 1:
            visibles = []
            for mensaje in self.lista[:self.max_mensajes]:
                visibles.extend(self._ajustar_lineas(mensaje, ancho - margen * 2))
            visibles = visibles[-self.max_mensajes:]
        else:
            lineas = self._ajustar_lineas(self.lista[0], ancho - margen * 2)
            inicio = self.pagina * self.max_mensajes
            visibles = lineas[inicio:inicio + self.max_mensajes]
        alto = 42 + len(visibles) * 27
        x = 12
        y = ventana.get_height() - alto - 12

        panel = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        panel.fill((12, 16, 24, 230))
        pygame.draw.rect(panel, (220, 190, 110), panel.get_rect(), 2, border_radius=8)
        ventana.blit(panel, (x, y))

        for indice, linea in enumerate(visibles):
            texto = self.font.render(linea, True, (255, 255, 255))
            ventana.blit(texto, (x + margen, y + 9 + indice * 27))

        if len(self.lista) > 1:
            quedan_paginas = True
        else:
            quedan_paginas = inicio + self.max_mensajes < len(lineas)
        ayuda = "E / SPACE - continuar" if quedan_paginas else "E / SPACE - cerrar"
        ayuda_render = self.font_ayuda.render(ayuda, True, (220, 190, 110))
        ventana.blit(ayuda_render, (x + ancho - ayuda_render.get_width() - margen, y + alto - 23))
