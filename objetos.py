import pygame
from recursos import cargar_sprite, cargar_sprite_bioma


SPRITES_POR_NOMBRE = {
    "Semillas": "berries.png",
    "Flor": "berries.png",
    "Hierbas": "berries.png",
    "Poción pequeña": "berries.png",
    "Poción mediana": "berries.png",
    "Bayas curativas": "berries.png",
    "Sandalia": "wood.png",
    "Libro viejo": "wood.png",
    "Madera": "wood.png",
    "Hacha escondida": "wood.png",
    "Hacha de cofre": "wood.png",
    "Arco de fresno": "wood.png",
    "Lanza del guardián": "enemigod.png",
    "Sable de cristal": "cristald.png",
    "Espada distorsionada": "enemigod2.png",
    "Martillo abisal": "enemigod3.png",
    "Piedra brillante": "rock.png",
    "Bomba": "rock.png",
    "Bomba fuerte": "rock.png",
    "Fragmentos de experiencia": "cristald.png",
    "Armadura": "cristald.png",
    "Armadura de Pato de Hule": "cristald.png",
    "Armadura Solar": "cristald.png",
    "Armadura de Dragón": "enemigod3.png",
    "Armadura Celestial": "cristald.png",
    "Botas del Viento": "caminod.png",
    "Botas Sombrías": "enemigod2.png",
    "Botas del Trueno": "cristald.png",
    "Escudo Real": "castillod.png",
    "Escudo de Cristal": "cristald.png",
    "Escudo Supremo": "enemigod3.png",
    "Corona Solar": "cristald.png",
    "Máscara Antigua": "rock.png",
    "Amuleto del Dragón": "enemigod3.png",
    "Capa Fantasmal": "enemigod2.png",
    "Corazón de Fénix": "berries.png",
    "Prisma Celestial": "cristald.png",
    "Sello de los Ancestros": "rock.png",
    "Fragmento del Vacío": "enemigod2.png",
}


class Objeto:
    def __init__(
        self, x, y, nombre, tipo, archivo_sprite=None, mision=None, *,
        damage=0, healing=0, attacks_per_second=0, quantity=1,
        descripcion="", oculto=False, recompensa_experiencia=0, defense=0,
        mundo_id=1, rareza="Común", bono_velocidad=0.0, bono_vida=0,
        bono_danio=0.0, bono_experiencia=0.0, bono_defensa=0.0,
        probabilidad_reflejo=0.0, bono_energia=0, revivir_combate=False,
        bono_dialogo=0.0,
    ):
        self.x = x
        self.y = y
        self.archivo_sprite = archivo_sprite or SPRITES_POR_NOMBRE.get(nombre)
        self.nombre = nombre
        self.tipo = tipo
        self.recogido = False
        self.mision = mision
        self.damage = max(0, int(damage))
        self.healing = max(0, int(healing))
        self.attacks_per_second = max(0.0, float(attacks_per_second))
        self.quantity = max(0, int(quantity))
        self.descripcion = descripcion
        self.oculto = oculto
        self.recompensa_experiencia = max(0, int(recompensa_experiencia))
        self.defense = max(0, min(90, int(defense)))
        self.mundo_id = mundo_id
        self.rareza = str(rareza)
        self.bono_velocidad = max(0.0, float(bono_velocidad))
        self.bono_vida = max(0, int(bono_vida))
        self.bono_danio = max(0.0, float(bono_danio))
        self.bono_experiencia = max(0.0, float(bono_experiencia))
        self.bono_defensa = max(0.0, min(0.9, float(bono_defensa)))
        self.probabilidad_reflejo = max(
            0.0, min(1.0, float(probabilidad_reflejo)),
        )
        self.bono_energia = max(0, int(bono_energia))
        self.revivir_combate = bool(revivir_combate)
        self.bono_dialogo = max(0.0, min(1.0, float(bono_dialogo)))

        self.sprite = (
            cargar_sprite(self.archivo_sprite, ancho=30, alto=30)
            if self.archivo_sprite is not None else None
        )
        if self.sprite is None:
            self.sprite = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.circle(self.sprite, (92, 98, 116), (15, 15), 13)
            pygame.draw.circle(self.sprite, (190, 196, 208), (15, 15), 13, 2)
            fuente = pygame.font.SysFont("Arial", 18, bold=True)
            etiqueta = fuente.render("?", True, (245, 245, 245))
            self.sprite.blit(etiqueta, etiqueta.get_rect(center=(15, 15)))

    def aplicar_sprite_bioma(self, mundo_id, variante=0):
        self.mundo_id = mundo_id
        if self.tipo not in ("recurso", "mision", "curativo", "curacion"):
            return
        sprite = cargar_sprite_bioma(
            mundo_id, "objetos", variante, ancho=30, alto=30,
        )
        if sprite is not None:
            self.sprite = sprite

    @property
    def attack_cooldown(self):
        if self.attacks_per_second <= 0:
            return 0
        return 1000 / self.attacks_per_second

    @property
    def attackCooldown(self):
        return self.attack_cooldown

    @property
    def name(self):
        return self.nombre

    @property
    def type(self):
        return self.tipo

    @property
    def tipo_objeto(self):
        return self.tipo

    @property
    def cantidad(self):
        return self.quantity

    @cantidad.setter
    def cantidad(self, valor):
        self.quantity = max(0, int(valor))

    @property
    def es_arma(self):
        return self.tipo in ("arma", "special") and self.attacks_per_second > 0

    @property
    def es_armadura(self):
        return self.tipo == "armadura"

    @property
    def es_botas(self):
        return self.tipo == "botas"

    @property
    def es_escudo(self):
        return self.tipo == "escudo"

    @property
    def es_reliquia(self):
        return self.tipo == "reliquia"

    def usar(self, personaje, enemigo=None, mensajes=None):
        if self.quantity <= 0:
            return False
        if self.healing > 0:
            vida_anterior = personaje.vida
            personaje.vida = min(personaje.vida_maxima, personaje.vida + self.healing)
            if personaje.vida == vida_anterior:
                return False
            if mensajes:
                mensajes.agregar(f"{self.nombre}: recuperaste {personaje.vida - vida_anterior} HP.")
        elif self.damage > 0 and enemigo is not None:
            daño = enemigo.recibir_daño(self.damage)
            if mensajes:
                mensajes.agregar(f"{self.nombre} hace {daño} de daño.")
        else:
            return False
        self.quantity -= 1
        return True

    def dibujar(self, ventana, cam_x, cam_y):
        if not self.recogido and not self.oculto:
            ventana.blit(self.sprite, (self.x - cam_x, self.y - cam_y))

    def interactuar(self, personaje, mensajes):
        if not self.recogido:
            agregado = personaje.inventario.agregar(self)
            if not agregado:
                return False
            registrar_desbloqueo(personaje, self)
            mensajes.agregar(f"Recogiste {self.nombre}")
            self.recogido = True
            if self.recompensa_experiencia:
                personaje.sistema_niveles.agregar_experiencia(
                    personaje, self.recompensa_experiencia, mensajes,
                )
            return True
        return False


def registrar_desbloqueo(personaje, objeto):
    if objeto.es_arma and hasattr(personaje, "armas_desbloqueadas"):
        if objeto.nombre not in personaje.armas_desbloqueadas:
            personaje.armas_desbloqueadas.append(objeto.nombre)
    if objeto.es_armadura and hasattr(personaje, "armaduras_desbloqueadas"):
        if objeto.nombre not in personaje.armaduras_desbloqueadas:
            personaje.armaduras_desbloqueadas.append(objeto.nombre)


def crear_objetos_iniciales():
    return [
        Objeto(
            -1, -1, "Pollo de Hule", "arma", damage=1,
            attacks_per_second=1, quantity=1,
            descripcion="Un pollo de hule lento, pero confiable.",
        ),
    ]


def crear_arma(nombre, damage, attacks_per_second, descripcion):
    return Objeto(
        -1, -1, nombre, "arma", damage=damage,
        attacks_per_second=attacks_per_second, quantity=1,
        descripcion=descripcion,
    )


def crear_armadura_final():
    return Objeto(
        -1, -1, "Armadura de Pato de Hule", "armadura",
        archivo_sprite="cristald.png", defense=55, quantity=1,
        descripcion="Una armadura legendaria ganada al Guardián Final.",
    )


def crear_contenido_prueba():
    from inventario import ARMADURAS_DISPONIBLES
    from expansion_contenido import crear_equipo_nuevo

    armas = (
        ("Pollo de Hule", 1, 1, "Un pollo de hule lento, pero confiable."),
        ("Hacha escondida", 2, 1.5, "Un arma ligera encontrada tras unos arbustos."),
        ("Espada del eco", 4, 2.5, "Una espada del segundo mundo."),
        ("Hacha de cofre", 5, 1.6, "Un arma hallada en un cofre raro."),
        ("Arco de fresno", 3, 2.2, "Un arco sencillo, rápido y preciso."),
        ("Lanza del guardián", 6, 1.4, "Una lanza recuperada de un guardián."),
        ("Sable de cristal", 7, 2.0, "Una hoja ligera con un filo brillante."),
        ("Espada distorsionada", 9, 1.7, "Una espada forjada en el Mundo Distorsionado."),
        ("Martillo abisal", 12, 0.9, "Un martillo pesado que rompe defensas."),
    )
    objetos = [
        crear_arma(nombre, daño, aps, descripcion)
        for nombre, daño, aps, descripcion in armas
    ]
    objetos.extend(
        Objeto(
            -1, -1, nombre, "armadura", defense=defensa,
            quantity=1, descripcion=f"Reduce el daño recibido en {defensa}%.",
        )
        for nombre, defensa in ARMADURAS_DISPONIBLES
    )
    objetos.extend((
        Objeto(-1, -1, "Poción pequeña", "curativo", healing=3, quantity=99),
        Objeto(-1, -1, "Poción mediana", "curativo", healing=6, quantity=99),
        Objeto(
            -1, -1, "Bayas curativas", "curativo",
            archivo_sprite="berries.png", healing=3, quantity=10,
            descripcion="Recuperan hasta 3 HP; cada baya se consume al usarse.",
        ),
        Objeto(-1, -1, "Bomba", "bomba", damage=2, quantity=99),
        Objeto(-1, -1, "Bomba fuerte", "bomba", damage=4, quantity=99),
        Objeto(
            -1, -1, "Fragmentos de experiencia", "recurso", quantity=99,
            recompensa_experiencia=10,
        ),
        Objeto(-1, -1, "Madera", "recurso", quantity=99),
        Objeto(-1, -1, "Semillas", "mision", quantity=10),
        Objeto(-1, -1, "Sandalia", "mision", quantity=10),
        Objeto(-1, -1, "Libro viejo", "mision", quantity=10),
        Objeto(-1, -1, "Flor", "mision", quantity=10),
        Objeto(-1, -1, "Piedra brillante", "mision", quantity=10),
        Objeto(-1, -1, "Hierbas", "mision", quantity=10),
    ))
    objetos.extend(crear_equipo_nuevo())
    return objetos
