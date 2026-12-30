"""Visita de prueba a los mundos finales y portales."""
from copy import copy
from ajustesjuego import TILE_SIZE
from casillas import casillas_de, casillas_de_rect
from misiones import SistemaMisiones
from puertas import Puerta
from expansion_mundos import CONFIGS


class ModoPrueba:
    def _activar_perfil_prueba(self):
        if self._perfil_normal_prueba is not None:
            return
        campos_jugador = (
            "inventario", "armas_desbloqueadas", "armaduras_desbloqueadas",
            "arma_equipada", "armadura_equipada", "botas_equipadas",
            "escudo_equipado", "reliquia_equipada", "_vida_maxima_base",
            "_energia_maxima_base", "vida", "energia", "nivel",
            "experiencia", "experiencia_total",
            "experiencia_necesaria", "x", "y", "spawn_x", "spawn_y",
        )
        inventario_original = self.jugador.inventario
        objetos_copiados = {
            id(objeto): copy(objeto)
            for objeto in inventario_original.objetos
        }
        inventario_copiado = type(inventario_original)()
        inventario_copiado.objetos = [
            objetos_copiados[id(objeto)]
            for objeto in inventario_original.objetos
        ]
        inventario_copiado.reconstruir_categorias()
        inventario_copiado.dinero = inventario_original.dinero
        jugador_guardado = {
            campo: getattr(self.jugador, campo)
            for campo in campos_jugador
            if campo not in ("inventario", "armas_desbloqueadas",
                             "armaduras_desbloqueadas", "arma_equipada")
        }
        jugador_guardado.update({
            "inventario": inventario_copiado,
            "armas_desbloqueadas": list(self.jugador.armas_desbloqueadas),
            "armaduras_desbloqueadas": list(self.jugador.armaduras_desbloqueadas),
            "arma_equipada": objetos_copiados.get(
                id(self.jugador.arma_equipada), self.jugador.arma_equipada,
            ),
        })
        self._perfil_normal_prueba = {
            "jugador": jugador_guardado,
            "sistema_misiones": self.sistema_misiones,
            "progreso_suspendido": self.sistema_misiones.progreso_suspendido,
            "mundos_desbloqueados": set(self.mundos.mundos_desbloqueados),
            "all_content_granted": self.all_content_granted,
            "progreso_porcentaje": self.progreso_porcentaje,
            "progreso_normal_porcentaje": self.progreso_normal_porcentaje,
            "nivel_maximo": self.jugador.sistema_niveles.nivel_maximo,
        }
        misiones_prueba = (
            *self.mapa.misiones,
            *(mision for npc in self.mapa.npcs for mision in npc.misiones),
        )
        self.sistema_misiones = SistemaMisiones(self.jugador, misiones_prueba)
        self.sistema_misiones.progreso_suspendido = True
        self.jugador.sistema_misiones = self.sistema_misiones
        self.jugador.sistema_niveles.nivel_maximo = 100
        self.mundos.mundos_desbloqueados.update({7, 8})
        self._otorgar_todo_el_contenido(incluir_secretos=True)
        self.jugador.nivel = 100
        self.jugador.experiencia = 0
        self.jugador.experiencia_necesaria = (
            self.jugador.sistema_niveles.requisito_para(100)
        )
        self.jugador.vida = self.jugador.vida_maxima
        self.jugador.energia = 50

    def _restaurar_perfil_normal_prueba(self):
        perfil = self._perfil_normal_prueba
        if perfil is None:
            return
        for campo, valor in perfil["jugador"].items():
            setattr(self.jugador, campo, valor)
        self.sistema_misiones = perfil["sistema_misiones"]
        self.jugador.sistema_misiones = self.sistema_misiones
        self.sistema_misiones.progreso_suspendido = perfil["progreso_suspendido"]
        self.mundos.mundos_desbloqueados = perfil["mundos_desbloqueados"]
        self.all_content_granted = perfil["all_content_granted"]
        self.progreso_porcentaje = perfil["progreso_porcentaje"]
        self.progreso_normal_porcentaje = perfil["progreso_normal_porcentaje"]
        self.jugador.sistema_niveles.nivel_maximo = perfil["nivel_maximo"]
        self._perfil_normal_prueba = None
        self.mensajes.agregar(
            "Saliste del modo de prueba; tu personaje normal fue restaurado."
        )

    def _crear_portal_prueba(self):
        if self._test_portal:
            return
        mapa_principal = self.mundos.obtener(1)
        roca = mapa_principal.elemento_secreto
        if roca is None:
            return
        centro = (
            roca.x // TILE_SIZE + 3,
            roca.y // TILE_SIZE,
        )
        ocupadas = casillas_de(mapa_principal.npcs)
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa_principal.cofres
        )
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in mapa_principal.objetos
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in mapa_principal.puertas
        )
        x, y = mapa_principal._buscar_posicion_libre(centro, ocupadas)
        self._test_portal = Puerta(
            x * TILE_SIZE, y * TILE_SIZE, 7, "Distorsión (prueba)",
        )

    def _crear_portal_oficial_final(self):
        mapa_principal = self.mundos.obtener(1)
        if any(puerta.destino == 7 for puerta in mapa_principal.puertas):
            return
        ocupadas = casillas_de(mapa_principal.npcs)
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa_principal.cofres
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in mapa_principal.puertas
        )
        x, y = mapa_principal._buscar_posicion_libre(
            (mapa_principal.ancho // 2 + 9, mapa_principal.alto // 2),
            ocupadas,
        )
        puerta = Puerta(
            x * TILE_SIZE, y * TILE_SIZE, 7, CONFIGS[7].nombre,
        )
        mapa_principal.puertas.append(puerta)

    def _crear_portal_mundo8(self):
        mapa_final = self.mundos.obtener(7)
        if any(puerta.destino == 8 for puerta in mapa_final.puertas):
            return
        ocupadas = casillas_de(mapa_final.npcs)
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa_final.cofres
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in mapa_final.puertas
        )
        x, y = mapa_final._buscar_posicion_libre(
            (mapa_final.ancho - 8, mapa_final.alto - 8), ocupadas,
        )
        mapa_final.puertas.append(
            Puerta(x * TILE_SIZE, y * TILE_SIZE, 8, CONFIGS[8].nombre),
        )

    def _crear_portal_prueba_mundo8(self):
        mapa_prueba = self.mundos._mapa_prueba
        if mapa_prueba is None or any(
            puerta.destino == 8 for puerta in mapa_prueba.puertas
        ):
            return
        ocupadas = casillas_de(mapa_prueba.npcs)
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa_prueba.cofres
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in mapa_prueba.puertas
        )
        x, y = mapa_prueba._buscar_posicion_libre(
            (mapa_prueba.ancho // 2 + 12, mapa_prueba.alto // 2), ocupadas,
        )
        mapa_prueba.puertas.append(
            Puerta(
                x * TILE_SIZE, y * TILE_SIZE, 8,
                "Mundo 8 (prueba)",
            ),
        )

    def _crear_portal_prueba_regreso_principal(self):
        mapa_prueba = self.mundos._mapa_prueba
        if mapa_prueba is None or any(
            puerta.destino == 1 for puerta in mapa_prueba.puertas
        ):
            return
        ocupadas = casillas_de(mapa_prueba.npcs)
        ocupadas.update(
            (cofre.x // TILE_SIZE, cofre.y // TILE_SIZE)
            for cofre in mapa_prueba.cofres
        )
        ocupadas.update(
            (objeto.x // TILE_SIZE, objeto.y // TILE_SIZE)
            for objeto in mapa_prueba.objetos
        )
        ocupadas.update(
            (puerta.x // TILE_SIZE, puerta.y // TILE_SIZE)
            for puerta in mapa_prueba.puertas
        )
        if mapa_prueba.castillo:
            ocupadas.update(casillas_de_rect(mapa_prueba.castillo.rect))
        x, y = mapa_prueba._buscar_posicion_libre(
            (mapa_prueba.ancho - 8, mapa_prueba.alto // 2), ocupadas,
        )
        mapa_prueba.puertas.append(
            Puerta(
                x * TILE_SIZE, y * TILE_SIZE, 1,
                self.mundos.obtener(1).nombre,
            ),
        )

    def _crear_portal_prueba_regreso(self):
        mapa_prueba = self.mundos._mapa_prueba
        if mapa_prueba is None:
            return
        salida = next(
            (puerta for puerta in mapa_prueba.puertas if puerta.destino == 7),
            None,
        )
        if salida:
            salida.nombre = "Regresar a la prueba"
            return
        ocupadas = casillas_de(mapa_prueba.puertas)
        x, y = mapa_prueba._buscar_posicion_libre(
            (mapa_prueba.ancho - 8, mapa_prueba.alto - 8), ocupadas,
        )
        mapa_prueba.puertas.append(
            Puerta(
                x * TILE_SIZE, y * TILE_SIZE, 7,
                "Regresar a la prueba",
            ),
        )
