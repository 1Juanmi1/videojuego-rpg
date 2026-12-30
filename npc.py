import pygame
import random
from ajustesjuego import TILE_SIZE
from recursos import cargar_sprite, cargar_sprite_bioma

class NPC:
    def __init__(self, x, y, nombre, dialogos, genero="masculino", archivo_sprite=None, mision=None):
        self.x = x
        self.y = y
        self.id = f"npc_{nombre.lower().replace(' ', '_')}"
        self.nombre = nombre
        self.dialogos = dialogos
        self.genero = genero
        self.dialogo_index = 0
        self.vida = 50
        self.vivo = True
        self.recogido = False
        self.mision = mision
        self.mundo_id = 1
        self.rol = ""
        self.oculto = False
        self.misiones = [mision] if mision is not None else []
        self.indice_mision = 0
        self.ancho = self.alto = TILE_SIZE
        self.sprite_offset_x = 0

        if archivo_sprite is None:
            archivo_sprite = "npc.png" if genero == "masculino" else "npc1.png"

        self.sprite = cargar_sprite(archivo_sprite, alto=TILE_SIZE)
        if self.sprite is not None:
            self.ancho = self.sprite.get_width()
            self.alto = self.sprite.get_height()
            self.sprite_offset_x = (TILE_SIZE - self.ancho) // 2
        else:
            self.sprite = pygame.Surface((self.ancho, self.alto))
            self.sprite.fill((0, 200, 0))

    def aplicar_sprite_bioma(self, mundo_id, variante=0):
        categoria = (
            "mujer"
            if self.genero.lower() in ("femenino", "mujer", "niña", "nina")
            else "hombre"
        )
        sprite = cargar_sprite_bioma(
            mundo_id, "npc", variante,
            subcategoria=categoria, alto=TILE_SIZE,
        )
        if sprite is None:
            return
        self.sprite = sprite
        self.ancho, self.alto = sprite.get_size()
        self.sprite_offset_x = (TILE_SIZE - self.ancho) // 2

    def hablar(self, nombre_jugador=None):
        if self.vivo:
            if not self.dialogos:
                return f"{self.nombre}: Hola."
            texto = self.dialogos[self.dialogo_index]
            self.dialogo_index = (self.dialogo_index + 1) % len(self.dialogos)
            if (
                self.rol != "bibliotecario"
                and nombre_jugador
                and random.random() < 0.15
            ):
                texto = f"Hola, {nombre_jugador}. {texto}"
            return f"{self.nombre} ({self.genero}): {texto}"
        else:
            return f"{self.nombre} ya no puede hablar..."

    def asignar_misiones(self, misiones, mundo_id):
        self.misiones = list(misiones)
        self.indice_mision = 0
        self.mision = self.misiones[0] if self.misiones else None
        self.mundo_id = mundo_id

    def avanzar_mision(self):
        if not self.mision or not self.mision.completada:
            return self.mision
        self.indice_mision += 1
        self.mision = (
            self.misiones[self.indice_mision]
            if self.indice_mision < len(self.misiones) else None
        )
        return self.mision

    def dibujar(self, ventana, cam_x, cam_y):
        if self.vivo and not self.oculto:
            pantalla_x = self.x + self.sprite_offset_x - cam_x
            pantalla_y = self.y - cam_y
            ventana.blit(self.sprite, (pantalla_x, pantalla_y))
            if self.rol == "bibliotecario":
                libro = pygame.Rect(
                    pantalla_x + self.ancho // 2 - 5,
                    pantalla_y + self.alto // 2,
                    10, 7,
                )
                pygame.draw.rect(ventana, (104, 65, 38), libro)
                pygame.draw.rect(ventana, (238, 220, 172), libro.inflate(-2, -2))
                pygame.draw.line(
                    ventana, (128, 95, 65), libro.center,
                    (libro.centerx, libro.bottom - 1),
                )
