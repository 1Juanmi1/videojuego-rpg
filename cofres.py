import random

import pygame

from ajustesjuego import TILE_SIZE
from objetos import Objeto, registrar_desbloqueo
from recursos import cargar_sprite, cargar_sprite_bioma
from biomas import PANELES_COFRES_POR_MUNDO


TABLAS_LOOT = {
    "comun": {
        "cantidad": (1, 3),
        "pesos": (("recurso", 55), ("curacion", 22), ("bomba", 15), ("experiencia", 8)),
    },
    "poco_comun": {
        "cantidad": (2, 4),
        "pesos": (("recurso", 30), ("curacion", 25), ("arma", 15), ("bomba", 18), ("experiencia", 12)),
    },
    "raro": {
        "cantidad": (2, 4),
        "pesos": (("arma", 35), ("curacion", 20), ("bomba", 20), ("recurso", 15), ("experiencia", 10)),
    },
    "epico": {
        "cantidad": (3, 4),
        "pesos": (("arma", 45), ("curacion", 15), ("bomba", 15), ("recurso", 10), ("experiencia", 15)),
    },
    "legendario": {
        "cantidad": (1, 2),
        "pesos": (("arma", 65), ("experiencia", 20), ("curacion", 15)),
    },
}

_SPRITES_COFRE = {}


def _sprite_cofre(mundo_id):
    if mundo_id not in _SPRITES_COFRE:
        panel = PANELES_COFRES_POR_MUNDO.get(mundo_id, 1)
        sprite = cargar_sprite_bioma(
            mundo_id, "objetos", prefijo=f"objeto_hoja4_p{panel:02d}_r1_c01",
            ancho=34, alto=34,
        )
        if sprite is None:
            sprite = pygame.Surface((34, 34), pygame.SRCALPHA)
            pygame.draw.rect(sprite, (88, 82, 105), (2, 8, 30, 24))
            pygame.draw.rect(sprite, (170, 165, 190), (2, 8, 30, 24), 2)
        _SPRITES_COFRE[mundo_id] = sprite
    return _SPRITES_COFRE[mundo_id]


class Cofre:
    def __init__(
        self, x, y, mundo_id, numero, rareza="comun", semilla=None, *,
        contenido=None, oculto=False, cuenta_progreso=True,
    ):
        self.x = x
        self.y = y
        self.mundo_id = mundo_id
        self.id = f"mundo_{mundo_id}_cofre_{numero}"
        self.rareza = rareza if rareza in TABLAS_LOOT else "comun"
        self.abierto = False
        self.recogido = False
        self.oculto = bool(oculto)
        self.es_cofre_oculto = bool(oculto)
        self.mision = None
        self.cuenta_progreso = bool(cuenta_progreso)
        self.sprite = _sprite_cofre(mundo_id)
        self._rng = random.Random(semilla)
        self.contenido = (
            list(contenido) if contenido is not None
            else self._generar_contenido()
        )
        for indice, objeto in enumerate(self.contenido):
            objeto.aplicar_sprite_bioma(mundo_id, indice)
        self.sprite_abierto = self.sprite.copy()
        pygame.draw.rect(
            self.sprite_abierto, (37, 31, 48), (8, 5, 18, 11),
        )
        pygame.draw.line(
            self.sprite_abierto, (170, 165, 190), (7, 15), (27, 15), 2,
        )
        self._xp = self._rng.randint(5, 15) if self.rareza == "comun" else self._rng.randint(15, 35)

    def _generar_contenido(self):
        tabla = TABLAS_LOOT[self.rareza]
        lo, hi = tabla["cantidad"]
        cantidad = self._rng.randint(lo, hi)
        categorias, pesos = zip(*tabla["pesos"])
        contenido = []
        for _ in range(cantidad):
            categoria = self._rng.choices(categorias, weights=pesos, k=1)[0]
            if categoria == "recurso":
                contenido.append(Objeto(
                    -1, -1, "Madera", "recurso", archivo_sprite="wood.png",
                    quantity=self._rng.randint(1, 3),
                    descripcion="Madera útil para intercambios.",
                ))
            elif categoria == "curacion":
                contenido.append(Objeto(
                    -1, -1, "Bayas curativas", "curativo",
                    archivo_sprite="berries.png", healing=3, quantity=1,
                    descripcion="Recupera 3 HP.",
                ))
            elif categoria == "bomba":
                contenido.append(Objeto(
                    -1, -1, "Bomba", "bomba", damage=2, quantity=1,
                    descripcion="Inflige 2 de daño en combate.",
                ))
            elif categoria == "arma":
                contenido.append(Objeto(
                    -1, -1, "Hacha de cofre", "arma",
                    archivo_sprite="wood.png", damage=2 + self.mundo_id // 2,
                    attacks_per_second=1.2 + min(self.mundo_id, 4) * 0.1,
                    quantity=1, descripcion="Un arma hallada en un cofre.",
                ))
            else:
                contenido.append(Objeto(
                    -1, -1, "Fragmentos de experiencia", "recurso",
                    quantity=self._rng.randint(1, 2),
                    descripcion="Fragmentos que conceden experiencia.",
                    recompensa_experiencia=10,
                ))
        if self.rareza == "raro":
            if not any(objeto.es_arma for objeto in contenido):
                contenido[0] = Objeto(
                    -1, -1, "Hacha de cofre", "arma", archivo_sprite="wood.png",
                    damage=2 + self.mundo_id // 2,
                    attacks_per_second=1.2 + min(self.mundo_id, 4) * 0.1,
                    quantity=1,
                    descripcion="Un arma hallada en un cofre raro.",
                )
            if not any(objeto.nombre == "Madera" for objeto in contenido):
                indice_reemplazo = next(
                    (
                        indice for indice, objeto in enumerate(contenido)
                        if not objeto.es_arma
                    ),
                    len(contenido) - 1,
                )
                contenido[indice_reemplazo] = Objeto(
                    -1, -1, "Madera", "recurso", archivo_sprite="wood.png",
                    quantity=self._rng.randint(1, 3),
                    descripcion="Madera útil para intercambios.",
                )
        if self.id.endswith("_cofre_1"):
            madera = next(
                (objeto for objeto in contenido if objeto.nombre == "Madera"),
                None,
            )
            if madera is not None:
                madera.quantity = max(3, madera.quantity)
            else:
                contenido[0] = Objeto(
                    -1, -1, "Madera", "recurso", archivo_sprite="wood.png",
                    quantity=3,
                    descripcion="Madera útil para intercambios.",
                )
        return contenido

    def interactuar(self, personaje, mensajes):
        if getattr(self, "revelar_solo_jefe", False) and self.oculto:
            mensajes.agregar("El cofre sigue sellado por la presencia del jefe.")
            return False
        if self.abierto:
            mensajes.agregar("Este cofre ya está abierto.")
            return False

        self.abierto = True
        self.recogido = True
        sistema = getattr(personaje, "sistema_misiones", None)
        for objeto in self.contenido:
            if personaje.inventario.agregar(objeto):
                registrar_desbloqueo(personaje, objeto)
                mensajes.agregar(f"El cofre contenía: {objeto.nombre} x{objeto.quantity}.")
                if sistema:
                    sistema.registrar_evento(
                        "recolectar", self.mundo_id,
                        cantidad=objeto.quantity,
                        evento_id=(self.id, objeto.nombre),
                        objetivo=objeto.nombre,
                    )
                if objeto.recompensa_experiencia:
                    personaje.sistema_niveles.agregar_experiencia(
                        personaje, objeto.recompensa_experiencia * objeto.quantity,
                        mensajes,
                    )
        personaje.sistema_niveles.agregar_experiencia(
            personaje, self._xp, mensajes,
        )
        if sistema:
            sistema.registrar_evento(
                "cofre", self.mundo_id, evento_id=self.id,
            )
            if self.es_cofre_oculto:
                sistema.registrar_evento(
                    "cofre_oculto", self.mundo_id, evento_id=self.id,
                )
        mensajes.agregar(f"¡Cofre {self.rareza} abierto! +{self._xp} EXP.")
        return True

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        if self.oculto:
            return
        sprite = self.sprite_abierto if self.abierto else self.sprite
        ventana.blit(sprite, (self.x - cam_x, self.y - cam_y))
