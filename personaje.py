import random

import pygame
from inventario import Inventario
from ajustesjuego import TILE_SIZE
from objetos import crear_objetos_iniciales
from progresion import SistemaNiveles
from recursos import cargar_sprite

class Personaje:
    def __init__(self, x, y, nombre="Jugador"):
        self.x = x
        self.y = y
        self.spawn_x = x
        self.spawn_y = y
        self._velocidad_base = 5
        self.ancho = TILE_SIZE
        self.alto = TILE_SIZE
        self.nombre = nombre
        self.armadura_equipada = None
        self.armaduras_desbloqueadas = []
        self._vida_maxima_base = 100
        self.vida = self._vida_maxima_base
        self._energia_maxima_base = 100
        self.energia = 50
        self.inventario = Inventario()
        self.armas_desbloqueadas = []
        for objeto in crear_objetos_iniciales():
            self.inventario.agregar(objeto)
            self.armas_desbloqueadas.append(objeto.nombre)
        self.arma_equipada = self.inventario.armas[0]
        self.botas_equipadas = None
        self.escudo_equipado = None
        self.reliquia_equipada = None
        self.nivel = 1
        self.experiencia = 0
        self.experiencia_total = 0
        self.sistema_niveles = SistemaNiveles()
        self.experiencia_necesaria = self.sistema_niveles.requisito_para(self.nivel)

        self.sprite = cargar_sprite("prota.png", ancho=self.ancho, alto=self.alto)
        if self.sprite is None:
            self.sprite = pygame.Surface((self.ancho, self.alto))
            self.sprite.fill((255, 0, 0))
        self._brillo_reliquia = None
        self._nombre_brillo_reliquia = None

    def _equipo_actual(self, categoria, nombre):
        return next(
            (
                objeto for objeto in getattr(self.inventario, categoria)
                if objeto.nombre == nombre and objeto.quantity > 0
            ),
            None,
        )

    def _reliquia(self):
        return self._equipo_actual("reliquias", self.reliquia_equipada)

    @property
    def velocidad(self):
        botas = self._equipo_actual("botas", self.botas_equipadas)
        reliquia = self._reliquia()
        bono = (
            (botas.bono_velocidad if botas else 0)
            + (reliquia.bono_velocidad if reliquia else 0)
        )
        return max(1, round(self._velocidad_base * (1 + bono)))

    @velocidad.setter
    def velocidad(self, valor):
        self._velocidad_base = max(1, int(valor))

    @property
    def vida_maxima(self):
        reliquia = self._reliquia()
        return self._vida_maxima_base + (
            reliquia.bono_vida if reliquia else 0
        )

    @vida_maxima.setter
    def vida_maxima(self, valor):
        reliquia = self._reliquia()
        self._vida_maxima_base = max(
            1, int(valor) - (reliquia.bono_vida if reliquia else 0),
        )

    @property
    def energia_maxima(self):
        reliquia = self._reliquia()
        return self._energia_maxima_base + (
            reliquia.bono_energia if reliquia else 0
        )

    def equipar(self, tipo, objeto):
        categorias = {
            "armadura": ("armaduras", "armadura_equipada"),
            "botas": ("botas", "botas_equipadas"),
            "escudo": ("escudos", "escudo_equipado"),
            "reliquia": ("reliquias", "reliquia_equipada"),
        }
        categoria = categorias.get(tipo)
        if (
            categoria is None or objeto not in self.inventario.objetos
            or objeto.tipo != tipo or objeto.quantity <= 0
        ):
            return False
        vida_maxima_anterior = self.vida_maxima
        energia_maxima_anterior = self.energia_maxima
        setattr(self, categoria[1], objeto.nombre)
        self.vida = min(
            self.vida_maxima,
            self.vida + max(0, self.vida_maxima - vida_maxima_anterior),
        )
        self.energia = min(
            self.energia_maxima,
            self.energia + max(0, self.energia_maxima - energia_maxima_anterior),
        )
        return True

    def mover(self, dx, dy, mapa, npcs, objetos):
        for eje, desplazamiento in (("x", dx), ("y", dy)):
            if not desplazamiento:
                continue
            nuevo_x = self.x + desplazamiento if eje == "x" else self.x
            nuevo_y = self.y + desplazamiento if eje == "y" else self.y
            rect_jugador = pygame.Rect(
                round(nuevo_x), round(nuevo_y), self.ancho, self.alto,
            )
            if mapa.colisiona_rect(rect_jugador):
                continue

            entidades = tuple(mapa.entidades_cercanas(nuevo_x, nuevo_y))
            bloqueado = False
            for npc in (entidad for entidad in entidades if hasattr(entidad, "vivo")):
                if npc.vivo and not npc.oculto and abs(nuevo_x - npc.x) < TILE_SIZE * 2 \
                        and abs(nuevo_y - npc.y) < TILE_SIZE * 2:
                    if rect_jugador.colliderect(
                        pygame.Rect(npc.x, npc.y, TILE_SIZE, TILE_SIZE),
                    ):
                        bloqueado = True
                        break
            if not bloqueado:
                for objeto in (
                    entidad for entidad in entidades
                    if hasattr(entidad, "recogido")
                ):
                    if objeto.recogido or objeto.oculto:
                        continue
                    if abs(nuevo_x - objeto.x) >= TILE_SIZE * 2 \
                            or abs(nuevo_y - objeto.y) >= TILE_SIZE * 2:
                        continue
                    ancho, alto = objeto.sprite.get_size()
                    if rect_jugador.colliderect(
                        pygame.Rect(objeto.x, objeto.y, ancho, alto),
                    ):
                        bloqueado = True
                        break
            if not bloqueado:
                self.x, self.y = nuevo_x, nuevo_y

    def actualizar(self, mapa, npcs, objetos, mensajes=None):
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_w]:
            self.mover(0, -self.velocidad, mapa, npcs, objetos)
        if teclas[pygame.K_s]:
            self.mover(0, self.velocidad, mapa, npcs, objetos)
        if teclas[pygame.K_a]:
            self.mover(-self.velocidad, 0, mapa, npcs, objetos)
        if teclas[pygame.K_d]:
            self.mover(self.velocidad, 0, mapa, npcs, objetos)

    def interactuar(
        self, npcs, objetos, mensajes, sistema_misiones=None,
        on_npc_interaction=None,
    ):
        centro_jugador = (self.x + self.ancho / 2, self.y + self.alto / 2)
        objetivos = []
        for npc in npcs:
            if npc.vivo and not npc.oculto:
                distancia = pygame.Vector2(
                    centro_jugador[0] - (npc.x + TILE_SIZE / 2),
                    centro_jugador[1] - (npc.y + TILE_SIZE / 2),
                ).length()
                if distancia <= TILE_SIZE * 1.5:
                    objetivos.append((distancia, "npc", npc))

        for objeto in objetos:
            if not objeto.recogido and not objeto.oculto:
                distancia = pygame.Vector2(
                    centro_jugador[0] - (objeto.x + TILE_SIZE / 2),
                    centro_jugador[1] - (objeto.y + TILE_SIZE / 2),
                ).length()
                if distancia <= TILE_SIZE * 1.5:
                    objetivos.append((distancia, "objeto", objeto))

        if not objetivos:
            mensajes.agregar("No hay nadie ni nada cerca para interactuar.")
            return False

        _, tipo, objetivo = min(objetivos, key=lambda entrada: entrada[0])
        if tipo == "objeto":
            recogido = objetivo.interactuar(self, mensajes)
            cantidad = getattr(objetivo, "quantity", None)
            if recogido and sistema_misiones and cantidad is not None:
                sistema_misiones.registrar_evento(
                    "recolectar", getattr(objetivo, "mundo_id", 1),
                    cantidad=cantidad,
                    evento_id=getattr(objetivo, "id", None),
                    objetivo=objetivo.nombre,
                )
            return False

        npc = objetivo
        if sistema_misiones and npc.rol != "bibliotecario":
            sistema_misiones.npcs_conocidos.add(
                f"{npc.mundo_id}:{npc.id}",
            )
            interaccion_id = sum(
                1
                for tipo_evento, mundo_id, evento_id
                in sistema_misiones._eventos_registrados
                if tipo_evento == "hablar"
                and mundo_id == npc.mundo_id
                and isinstance(evento_id, tuple)
                and evento_id[0] == npc.id
            ) + 1
            sistema_misiones.registrar_evento(
                "hablar", npc.mundo_id,
                evento_id=(npc.id, interaccion_id),
                objetivo=npc.rol or npc.id,
            )
            if npc.rol == "mercader":
                madera = next(
                    (
                        objeto for objeto in self.inventario.recursos
                        if objeto.nombre == "Madera" and objeto.quantity > 0
                    ),
                    None,
                )
                if madera is not None:
                    madera.quantity -= 1
                    if madera.quantity == 0:
                        self.inventario.remover(madera)
                    from objetos import Objeto

                    self.inventario.agregar(Objeto(
                        -1, -1, "Bayas curativas", "curativo",
                        archivo_sprite="berries.png", healing=3,
                        quantity=1,
                        descripcion="Recupera 3 HP.",
                    ))
                    intercambio_id = sum(
                        1
                        for tipo_evento, mundo_id, evento_id
                        in sistema_misiones._eventos_registrados
                        if tipo_evento == "comercio"
                        and mundo_id == npc.mundo_id
                        and isinstance(evento_id, tuple)
                        and evento_id[0] == npc.id
                    ) + 1
                    sistema_misiones.registrar_evento(
                        "comercio", npc.mundo_id,
                        evento_id=(npc.id, intercambio_id),
                        objetivo=npc.rol,
                    )
                    mensajes.agregar(
                        "Intercambio: entregaste 1 Madera y recibiste bayas curativas."
                    )
                else:
                    mensajes.agregar(
                        "El mercader busca madera para hacer un intercambio."
                    )
        if npc.mision and npc.mision.completada:
            npc.avanzar_mision()
        mensajes.agregar(npc.hablar(self.nombre))
        reliquia = self._reliquia()
        if reliquia and reliquia.bono_dialogo \
                and random.random() < reliquia.bono_dialogo:
            mensajes.agregar(
                "La Máscara Antigua revela un secreto en las palabras de "
                f"{npc.nombre}."
            )
        mision = npc.mision
        if mision is None or mision.completada:
            return (
                bool(on_npc_interaction(npc))
                if on_npc_interaction is not None else False
            )

        mision_nueva = not mision.activa
        if mision_nueva:
            if sistema_misiones:
                sistema_misiones.aceptar(mision)
            else:
                mision.aceptar()
            mensajes.agregar(f"Misión: {mision.descripcion}")
            if mision.objetivo_tipo == "enemigo":
                mensajes.agregar(
                    f"Progreso: {mision.progreso}/{mision.progreso_requerido}"
                )
        elif mision.objetivo_tipo == "enemigo":
            mensajes.agregar(
                f"Progreso: {mision.progreso}/{mision.progreso_requerido}"
            )

        if mision.objeto_requerido:
            objeto_mision = next(
                (objeto for objeto in self.inventario.objetos
                 if objeto.nombre == mision.objeto_requerido
                 and objeto.quantity > 0),
                None,
            )
            if objeto_mision is not None:
                if objeto_mision.quantity > 1:
                    objeto_mision.quantity -= 1
                else:
                    self.inventario.remover(objeto_mision)
                if sistema_misiones:
                    sistema_misiones.completar(mision, mensajes)
                else:
                    mision.completar()
                    mensajes.agregar(f"¡Misión completada! Entregaste {mision.objeto_requerido}.")
            elif not mision_nueva:
                mensajes.agregar(f"Encargo pendiente: {mision.descripcion}")
        return (
            bool(on_npc_interaction(npc))
            if on_npc_interaction is not None else False
        )

    def dibujar(self, ventana, cam_x=0, cam_y=0):
        reliquia = self._reliquia()
        if reliquia:
            if self._nombre_brillo_reliquia != reliquia.nombre:
                brillo = pygame.Surface((72, 72), pygame.SRCALPHA)
                color = (
                    (255, 199, 82) if reliquia.nombre == "Corona Solar"
                    else (164, 132, 255)
                    if reliquia.nombre in ("Capa Fantasmal", "Fragmento del Vacío")
                    else (104, 218, 255)
                )
                for radio, alpha in ((34, 14), (27, 20), (20, 26)):
                    pygame.draw.circle(
                        brillo, (*color, alpha),
                        (36, 36), radio,
                    )
                self._brillo_reliquia = brillo
                self._nombre_brillo_reliquia = reliquia.nombre
            pulso = 88 + int(
                28 * (1 + pygame.time.get_ticks() % 1200 / 1200)
            )
            self._brillo_reliquia.set_alpha(min(144, pulso))
            ventana.blit(
                self._brillo_reliquia,
                (
                    self.x + self.ancho // 2 - 36 - cam_x,
                    self.y + self.alto // 2 - 36 - cam_y,
                ),
            )
        ventana.blit(self.sprite, (self.x - cam_x, self.y - cam_y))
