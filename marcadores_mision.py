import pygame

from ajustesjuego import TILE_SIZE


class MarcadorMision:
    COLORES = {
        "burbujas": (97, 214, 194),
        "pieza": (235, 222, 175),
        "anomalia": (202, 109, 245),
        "objeto_distorsionado": (243, 100, 174),
    }

    def __init__(self, x, y, mundo_id, tipo, numero):
        self.x = x
        self.y = y
        self.mundo_id = mundo_id
        self.tipo_evento = tipo
        self.id = f"mundo_{mundo_id}_{tipo}_{numero}"
        self.nombre = {
            "burbujas": "zona de burbujas",
            "pieza": "pieza de ajedrez",
            "anomalia": "anomalía",
            "objeto_distorsionado": "objeto distorsionado",
        }[tipo]
        self.oculto = tipo in ("anomalia", "objeto_distorsionado")
        self.recogido = False
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        self.sprite = pygame.Surface((30, 30), pygame.SRCALPHA)
        color = self.COLORES[tipo]
        pygame.draw.circle(self.sprite, color, (15, 15), 11)
        pygame.draw.circle(self.sprite, (245, 245, 255), (15, 15), 11, 2)

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        if self.oculto or self.recogido:
            return
        ventana.blit(self.sprite, (self.x - cam_x, self.y - cam_y))
