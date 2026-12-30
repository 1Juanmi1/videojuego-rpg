import pygame

from ajustesjuego import TILE_SIZE
from recursos import cargar_sprite


class Puerta:
    _font = None

    def __init__(self, x, y, destino, nombre):
        self.x = x
        self.y = y
        self.destino = destino
        self.nombre = nombre
        self.rect = pygame.Rect(x + 5, y + 4, TILE_SIZE - 10, TILE_SIZE - 8)

    def cerca_de(self, personaje):
        rect_personaje = pygame.Rect(
            personaje.x, personaje.y, personaje.ancho, personaje.alto,
        )
        return rect_personaje.inflate(TILE_SIZE, TILE_SIZE).colliderect(self.rect)

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        rect = self.rect.move(-cam_x, -cam_y)
        pygame.draw.rect(ventana, (28, 31, 45), rect, border_radius=8)
        pygame.draw.rect(ventana, (100, 215, 235), rect, 3, border_radius=8)
        pygame.draw.ellipse(
            ventana, (80, 175, 220), rect.inflate(-12, -12),
        )
        if self._font is None:
            self.__class__._font = pygame.font.SysFont("Arial", 11, bold=True)
        etiqueta = self._font.render(self.nombre, True, (255, 255, 255))
        ventana.blit(
            etiqueta,
            etiqueta.get_rect(midbottom=(rect.centerx, rect.top - 2)),
        )


class ElementoSecreto:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x + 10, y + 18, TILE_SIZE - 20, TILE_SIZE - 18)
        self.interacciones = 0
        self.recompensado = False
        self.fisurada = False

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        rect = self.rect.move(-cam_x, -cam_y)
        pygame.draw.ellipse(ventana, (110, 115, 125), rect)
        pygame.draw.circle(ventana, (175, 180, 190), (rect.centerx - 4, rect.centery - 2), 2)
        pygame.draw.circle(ventana, (175, 180, 190), (rect.centerx + 4, rect.centery - 2), 2)
        if self.fisurada:
            grieta = (
                (rect.centerx - 1, rect.top + 2),
                (rect.centerx + 1, rect.centery - 1),
                (rect.centerx - 2, rect.centery + 1),
                (rect.centerx + 1, rect.bottom - 2),
            )
            pygame.draw.lines(ventana, (36, 126, 232), False, grieta, 4)
            pygame.draw.lines(ventana, (174, 238, 255), False, grieta, 1)


class CastilloFinal:
    def __init__(self, x, y, ancho, alto):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.sprite = cargar_sprite(
            "castillod.png", ancho=ancho, alto=alto,
        )
        self.desbloqueado = False
        self.jefe = None
        self.mensaje_desbloqueo_mostrado = False
        self.mensaje_victoria_mostrado = False
        self.puerta_rect = pygame.Rect(
            self.rect.centerx - TILE_SIZE // 2,
            self.rect.bottom - TILE_SIZE * 3,
            TILE_SIZE,
            TILE_SIZE * 2,
        )

    def cerca_de(self, personaje):
        rect_personaje = pygame.Rect(
            personaje.x, personaje.y, personaje.ancho, personaje.alto,
        )
        return rect_personaje.inflate(
            TILE_SIZE * 2, TILE_SIZE * 3,
        ).colliderect(self.puerta_rect)

    def desbloquear(self):
        if self.desbloqueado:
            return False
        self.desbloqueado = True
        if self.jefe is not None:
            self.jefe.activo = True
        return True

    def bloquear(self):
        if not self.desbloqueado:
            return False
        self.desbloqueado = False
        if self.jefe is not None and not self.jefe.derrotado:
            self.jefe.activo = False
        return True

    def colisiona_rect(self, rect):
        if not rect.colliderect(self.rect):
            return False
        if not self.desbloqueado:
            return True

        grosor = TILE_SIZE
        paredes = (
            pygame.Rect(self.rect.left, self.rect.top, self.rect.width, grosor * 2),
            pygame.Rect(
                self.rect.left, self.rect.top + grosor * 2,
                grosor, self.rect.height - grosor * 4,
            ),
            pygame.Rect(
                self.rect.right - grosor, self.rect.top + grosor * 2,
                grosor, self.rect.height - grosor * 4,
            ),
        )
        pared_inferior = pygame.Rect(
            self.rect.left, self.rect.bottom - grosor * 2,
            self.rect.width, grosor * 2,
        )
        paredes += (
            pygame.Rect(
                pared_inferior.left, pared_inferior.top,
                self.puerta_rect.left - pared_inferior.left,
                pared_inferior.height,
            ),
            pygame.Rect(
                self.puerta_rect.right, pared_inferior.top,
                pared_inferior.right - self.puerta_rect.right,
                pared_inferior.height,
            ),
        )
        return any(rect.colliderect(pared) for pared in paredes)

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        posicion = (self.rect.x - cam_x, self.rect.y - cam_y)
        if self.sprite is not None:
            ventana.blit(self.sprite, posicion)
        else:
            pygame.draw.rect(
                ventana, (52, 43, 70),
                self.rect.move(-cam_x, -cam_y),
            )

        puerta = self.puerta_rect.move(-cam_x, -cam_y)
        color = (105, 55, 70) if self.desbloqueado else (150, 45, 60)
        pygame.draw.rect(ventana, color, puerta, border_radius=5)
        pygame.draw.rect(ventana, (225, 190, 130), puerta, 2, border_radius=5)
        if not self.desbloqueado:
            pygame.draw.line(
                ventana, (242, 205, 95),
                (puerta.left + 5, puerta.centery),
                (puerta.right - 5, puerta.centery), 3,
            )


class CastilloMundo(CastilloFinal):
    def colisiona_rect(self, rect):
        return rect.colliderect(self.rect)


class GeneradorCuracion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
        self.sprite = cargar_sprite("regeneradord.png", ancho=38, alto=38)

    def cerca_de(self, personaje):
        rect_personaje = pygame.Rect(
            personaje.x, personaje.y, personaje.ancho, personaje.alto,
        )
        return rect_personaje.inflate(
            TILE_SIZE, TILE_SIZE,
        ).colliderect(self.rect)

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        destino = self.rect.move(-cam_x, -cam_y)
        if self.sprite is not None:
            ventana.blit(self.sprite, self.sprite.get_rect(center=destino.center))
            return
        pygame.draw.polygon(
            ventana, (105, 76, 150),
            (
                (destino.centerx, destino.top),
                (destino.right, destino.centery),
                (destino.centerx, destino.bottom),
                (destino.left, destino.centery),
            ),
        )
