"""Porcentaje oficial y recompensas por completar."""
from expansion_contenido import TOTAL_MISIONES_PROGRESO


class Progreso:
    def _misiones_regulares_del_mundo(self, mundo_id):
        mapa = self.mundos.obtener(mundo_id)
        misiones = {
            mision.id: mision
            for mision in (
                *mapa.misiones,
                *(
                    mision for npc in mapa.npcs
                    for mision in npc.misiones
                ),
            )
            if not mision.es_secreta and mision.objetivo_tipo != "secreto"
        }
        return tuple(misiones.values())

    def _progreso_misiones_regulares(self, mundo_id):
        misiones = self._misiones_regulares_del_mundo(mundo_id)
        return sum(mision.completada for mision in misiones), len(misiones)

    def _actualizar_porcentaje(self):
        mundos_objetivo = {1, 2, 3, 4, 5, 6}
        misiones_objetivo = [
            mision
            for mision in self.sistema_misiones.misiones.values()
            if mision.id.startswith("expansion_M")
            and mision.mundo_id in mundos_objetivo
        ]
        cofres_objetivo = [
            cofre
            for mundo_id, mapa in self.mundos.mundos.items()
            if mundo_id in mundos_objetivo
            for cofre in mapa.cofres if cofre.cuenta_progreso
        ]
        secretos_objetivo = [
            mapa.elemento_secreto
            for mundo_id, mapa in self.mundos.mundos.items()
            if mundo_id in {2, 3, 4, 5, 6} and mapa.elemento_secreto
        ]
        mundos = len(self.mundos.mundos_visitados & mundos_objetivo)
        misiones = sum(mision.completada for mision in misiones_objetivo)
        cofres = sum(cofre.abierto for cofre in cofres_objetivo)
        secretos = sum(secreto.recompensado for secreto in secretos_objetivo)
        maximo = 6 + TOTAL_MISIONES_PROGRESO + 26 + 5
        conseguido = mundos + misiones + cofres + secretos
        self.progreso_normal_porcentaje = round(100 * conseguido / maximo, 2)
        self.progreso_porcentaje = self.progreso_normal_porcentaje
        self.sistema_misiones.progreso_porcentaje = self.progreso_porcentaje
        if self.progreso_normal_porcentaje >= 100:
            self.official_world6_unlocked = True
            self.official_world7_unlocked = True
            self.mundos.mundos_desbloqueados.add(7)
            self._crear_portal_oficial_final()
        if self.progreso_porcentaje >= 100:
            self._otorgar_todo_el_contenido()

    def _otorgar_todo_el_contenido(self, incluir_secretos=False):
        tiene_mascara = any(
            objeto.nombre == "Máscara Antigua"
            for objeto in self.jugador.inventario.reliquias
        )
        if self.all_content_granted:
            if incluir_secretos and not tiene_mascara:
                from expansion_contenido import crear_equipo

                self.jugador.inventario.agregar(
                    crear_equipo("Máscara Antigua"),
                )
            return False
        from objetos import crear_contenido_prueba

        contenido = crear_contenido_prueba()
        if not incluir_secretos:
            contenido = [
                objeto for objeto in contenido
                if objeto.nombre != "Máscara Antigua"
            ]
        for objeto in contenido:
            self.jugador.inventario.agregar(objeto)
        self.jugador.armas_desbloqueadas = [
            arma.nombre for arma in self.jugador.inventario.armas
        ]
        self.jugador.armaduras_desbloqueadas = [
            armadura.nombre for armadura in self.jugador.inventario.armaduras
        ]
        if self.jugador.arma_equipada is None and self.jugador.inventario.armas:
            self.jugador.arma_equipada = self.jugador.inventario.armas[0]
        if (
            self.jugador.armadura_equipada is None
            and self.jugador.inventario.armaduras
        ):
            self.jugador.armadura_equipada = (
                self.jugador.inventario.armaduras[-1].nombre
            )
        self.all_content_granted = True
        self.mensajes.agregar(
            "Contenido especial desbloqueado: armas, armaduras, objetos y recursos."
        )
        return True
