class Mision:
    def __init__(
        self, nombre, descripcion, tipo="secundaria", objeto_requerido=None, *,
        id=None, dificultad="facil", objetivo_tipo="objeto",
        objetivo_enemigo=None, required_progress=1,
        recompensa_experiencia=20, recompensa_objeto=None,
        recompensas_objeto=(),
        es_mision_npc=True, mundo_id=None, objetivo_objeto=None,
        objetivo_evento=None, objetivo_npc=None, es_secreta=None,
    ):
        self.id = id or nombre.lower().replace(" ", "_")
        self.nombre = nombre
        self.descripcion = descripcion
        self.tipo = tipo
        self.dificultad = dificultad
        self.objeto_requerido = objeto_requerido
        self.objetivo_tipo = "objeto" if objeto_requerido else objetivo_tipo
        self.objetivo_enemigo = objetivo_enemigo
        self.objetivo_objeto = (
            tuple(objetivo_objeto)
            if isinstance(objetivo_objeto, (list, tuple))
            else objetivo_objeto
        )
        self.objetivo_evento = objetivo_evento
        self.objetivo_npc = objetivo_npc
        self.es_secreta = (
            objetivo_tipo == "secreto" if es_secreta is None else bool(es_secreta)
        )
        self.progreso = 0
        self.progreso_requerido = max(1, int(required_progress))
        self.recompensa_experiencia = max(0, int(recompensa_experiencia))
        self.recompensa_objeto = recompensa_objeto
        self.recompensas_objeto = tuple(
            objeto for objeto in (
                *((recompensa_objeto,) if recompensa_objeto is not None else ()),
                *recompensas_objeto,
            )
            if objeto is not None
        )
        self.es_mision_npc = es_mision_npc
        self.mundo_id = mundo_id
        self.activa = False
        self.completada = False
        self.recompensa_entregada = False

    def aceptar(self):
        if not self.completada:
            self.activa = True

    def avanzar(self, cantidad=1):
        if not self.activa or self.completada:
            return False
        self.progreso = min(self.progreso_requerido, self.progreso + max(0, int(cantidad)))
        return self.progreso >= self.progreso_requerido

    def completar(self):
        if self.completada:
            return False
        self.progreso = self.progreso_requerido
        self.completada = True
        self.activa = False
        return True


class SistemaMisiones:
    def __init__(self, jugador, misiones=()):
        self.jugador = jugador
        self.misiones = {}
        self.completed_npc_missions = 0
        self.mundos_descubiertos = {1}
        self.npcs_conocidos = set()
        self.cofres_abiertos = set()
        self._eventos_registrados = set()
        self._historial_eventos = []
        self.progreso_suspendido = False
        for mision in misiones:
            self.registrar(mision)

    @property
    def completedNPCMissions(self):
        return self.completed_npc_missions

    def registrar(self, mision):
        self.misiones[mision.id] = mision

    def aceptar(self, mision):
        self.registrar(mision)
        mision.aceptar()
        if mision.activa and not self.progreso_suspendido:
            self._reproducir_historial(mision)

    def completar(self, mision, mensajes=None):
        self.registrar(mision)
        if not mision.completar():
            return False
        if not mision.recompensa_entregada:
            mision.recompensa_entregada = True
            self.jugador.sistema_niveles.agregar_experiencia(
                self.jugador, mision.recompensa_experiencia, mensajes,
            )
            if mision.es_mision_npc:
                self.completed_npc_missions += 1
            for objeto in mision.recompensas_objeto:
                if self.jugador.inventario.agregar(objeto) and mensajes:
                    mensajes.agregar(f"Recibiste {objeto.nombre}.")
            self.registrar_evento(
                "mision", mision.mundo_id,
                evento_id=mision.id, objetivo=mision.id,
                mensajes=mensajes,
            )
        if mensajes:
            mensajes.agregar(f"¡Misión completada! {mision.nombre}")
        return True

    def registrar_derrota(self, enemigo, mensajes=None):
        eventos = self.registrar_evento(
            "enemigo", enemigo.mundo_id, mensajes=mensajes,
            evento_id=enemigo.id, objetivo=enemigo.categoria,
        )
        if enemigo.es_jefe_final:
            eventos.extend(self.registrar_evento(
                "jefe", enemigo.mundo_id,
                evento_id=enemigo.id, objetivo=enemigo.categoria,
            ))
        if enemigo.mundo_id == 8 and not enemigo.es_jefe_final:
            eventos.extend(self.registrar_evento(
                "guardianes", enemigo.mundo_id,
                evento_id=enemigo.id, objetivo=enemigo.categoria,
            ))
        return eventos

    def registrar_evento(
        self, tipo, mundo_id, cantidad=1, mensajes=None, evento_id=None,
        objetivo=None,
    ):
        if self.progreso_suspendido:
            return []
        clave_evento = (tipo, mundo_id, evento_id)
        if evento_id is not None and clave_evento in self._eventos_registrados:
            return []
        if evento_id is not None:
            self._eventos_registrados.add(clave_evento)
        entrada_historial = (
            tipo, mundo_id, max(1, int(cantidad)), objetivo, evento_id,
        )
        if evento_id is not None:
            self._historial_eventos.append(entrada_historial)
        if tipo == "explorar":
            self.mundos_descubiertos.add(mundo_id)
        if tipo == "cofre" and evento_id is not None:
            self.cofres_abiertos.add(evento_id)

        completadas = []
        for mision in tuple(self.misiones.values()):
            if not self._evento_aplica(mision, tipo, mundo_id, objetivo):
                continue
            if self._aplicar_evento_a_mision(
                mision, cantidad, mensajes,
            ):
                completadas.append(mision)
        return completadas

    @staticmethod
    def _evento_aplica(mision, tipo, mundo_id, objetivo):
        if (
            not mision.activa
            or mision.objetivo_tipo != tipo
            or mision.mundo_id not in (None, mundo_id)
        ):
            return False
        if tipo == "enemigo" and mision.objetivo_enemigo not in (
            None, objetivo,
        ):
            return False
        if tipo == "recolectar":
            target = mision.objetivo_objeto
            if target == "coleccionables":
                from expansion_contenido import COLECCIONABLES_POR_MUNDO

                return objetivo in {
                    entrada[0]
                    for coleccion in COLECCIONABLES_POR_MUNDO.values()
                    for entrada in coleccion
                }
            if target is None:
                return True
            targets = target if isinstance(target, tuple) else (target,)
            return objetivo in targets
        if tipo in ("hablar", "comercio"):
            if mision.objetivo_evento and objetivo != mision.objetivo_evento:
                return False
            if mision.objetivo_npc and objetivo != mision.objetivo_npc:
                return False
            return True
        if tipo in ("anomalia", "objeto_distorsionado", "pieza") \
                and mision.objetivo_evento:
            return objetivo == mision.objetivo_evento
        return True

    def _aplicar_evento_a_mision(self, mision, cantidad, mensajes):
        if mision.avanzar(cantidad):
            self.completar(mision, mensajes)
            return True
        if mensajes:
            mensajes.agregar(
                f"{mision.nombre}: {mision.progreso}/{mision.progreso_requerido}"
            )
        return False

    def reparar_progreso(self):
        """Pone al día las misiones activas que quedaron atrasadas."""
        for mision in tuple(self.misiones.values()):
            if not mision.activa or mision.completada:
                continue
            total = sum(
                cantidad
                for tipo, mundo_id, cantidad, objetivo, _ in self._historial_eventos
                if self._evento_aplica(mision, tipo, mundo_id, objetivo)
            )
            if total > mision.progreso:
                self._aplicar_evento_a_mision(
                    mision, total - mision.progreso, None,
                )

    def _reproducir_historial(self, mision):
        for tipo, mundo_id, cantidad, objetivo, _evento_id in tuple(
            self._historial_eventos
        ):
            if not self._evento_aplica(mision, tipo, mundo_id, objetivo):
                continue
            if self._aplicar_evento_a_mision(mision, cantidad, None):
                return
