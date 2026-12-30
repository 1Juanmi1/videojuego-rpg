import json
import logging
import math
import os
from pathlib import Path
import shutil
import tempfile
import time

import pygame

from enemigos import TIPOS_ENEMIGOS
from misiones import SistemaMisiones
from objetos import Objeto, SPRITES_POR_NOMBRE
from rutas import (
    NOMBRE_GUARDADO, migrar_guardado_anterior, ruta_datos_usuario,
)


class GestorGuardado:
    VERSION = 7

    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta is not None else (
            ruta_datos_usuario() / NOMBRE_GUARDADO
        )
        if ruta is None:
            try:
                migrar_guardado_anterior(self.ruta)
            except OSError:
                logging.exception(
                    "No se pudo copiar la partida anterior a %s.",
                    self.ruta,
                )

    @property
    def existe(self):
        return self.ruta.is_file()

    def respaldar(self):
        """Copia la partida actual antes de empezar una nueva."""
        if not self.existe:
            return None
        marca = time.strftime("%Y%m%d_%H%M%S")
        destino = self.ruta.with_name(f"{self.ruta.stem}_respaldo_{marca}.json")
        shutil.copy2(self.ruta, destino)
        return destino

    def guardar(self, juego):
        datos = self._serializar(juego)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporal = tempfile.mkstemp(
            prefix=f".{self.ruta.stem}_",
            suffix=".tmp",
            dir=self.ruta.parent,
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
                archivo.flush()
                os.fsync(archivo.fileno())
            os.replace(temporal, self.ruta)
        except (OSError, TypeError, ValueError):
            try:
                os.unlink(temporal)
            except FileNotFoundError:
                pass
            raise

    def cargar(self, juego):
        if not self.existe:
            return False
        try:
            with self.ruta.open("r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (OSError, json.JSONDecodeError) as error:
            logging.exception("No se pudo leer la partida guardada: %s", error)
            raise ValueError("El archivo de guardado no es válido.") from error
        datos = self._validar_datos(datos)
        # Salir del perfil de prueba antes de cargar, para no mezclar estados.
        juego._restaurar_perfil_normal_prueba()
        juego.batalla = None
        juego.en_casa = False
        juego.casa_actual = None
        self._restaurar(juego, datos)
        return True

    def _serializar(self, juego):
        jugador = juego.jugador
        mapas = {
            str(mundo_id): self._serializar_mapa(mapa)
            for mundo_id, mapa in juego.mundos.mundos.items()
        }
        return {
            "version": self.VERSION,
            "jugador": {
                "nombre": jugador.nombre,
                "x": jugador.x,
                "y": jugador.y,
                "nivel": jugador.nivel,
                "experiencia": jugador.experiencia,
                "experiencia_total": jugador.experiencia_total,
                "experiencia_necesaria": jugador.experiencia_necesaria,
                "vida": jugador.vida,
                "vida_maxima": jugador.vida_maxima,
                "energia": jugador.energia,
                "energia_maxima_base": jugador._energia_maxima_base,
                "vida_maxima_base": jugador._vida_maxima_base,
                "inventario": [self._serializar_objeto(objeto) for objeto in jugador.inventario.objetos],
                "arma_equipada": jugador.arma_equipada.nombre if jugador.arma_equipada else None,
                "armas_desbloqueadas": sorted({
                    arma.nombre for arma in jugador.inventario.armas
                }),
                "armadura_equipada": jugador.armadura_equipada,
                "armaduras_desbloqueadas": list(jugador.armaduras_desbloqueadas),
                "botas_equipadas": jugador.botas_equipadas,
                "escudo_equipado": jugador.escudo_equipado,
                "reliquia_equipada": jugador.reliquia_equipada,
            },
            "mundo_actual": juego.mundos.mundo_actual_id,
            "test_world_seed": (
                juego.mundos._mapa_prueba._semilla
                if juego.mundos.modo_prueba
                and juego.mundos._mapa_prueba is not None
                else None
            ),
            "test_worlds": {
                str(mundo_id): {
                    "semilla": mapa._semilla,
                    "estado": self._serializar_mapa(mapa),
                }
                for mundo_id, mapa in juego.mundos._mapas_prueba.items()
            },
            "test_world_state": (
                self._serializar_mapa(juego.mundos._mapa_prueba)
                if juego.mundos.modo_prueba
                and juego.mundos._mapa_prueba is not None
                else None
            ),
            "mundos_visitados": sorted(juego.mundos.mundos_visitados),
            "mundos_descubiertos": sorted(
                juego.sistema_misiones.mundos_descubiertos,
            ),
            "mundos_desbloqueados": sorted(
                getattr(juego.mundos, "mundos_desbloqueados", {1, 2, 3, 4, 5, 6}),
            ),
            "posiciones_mundo": {
                str(k): list(v) for k, v in juego.mundos.posiciones.items()
            },
            "mapas": mapas,
            "misiones": {
                mision.id: {
                    "progreso": mision.progreso,
                    "activa": mision.activa,
                    "completada": mision.completada,
                    "recompensa_entregada": mision.recompensa_entregada,
                }
                for mision in juego.sistema_misiones.misiones.values()
            },
            "completed_npc_missions": juego.sistema_misiones.completed_npc_missions,
            "npcs_conocidos": sorted(juego.sistema_misiones.npcs_conocidos),
            "eventos_registrados": [
                list(clave) for clave in juego.sistema_misiones._eventos_registrados
            ],
            "cofres_abiertos": sorted(juego.sistema_misiones.cofres_abiertos),
            "salas_reclamadas": sorted(juego.salas_reclamadas),
            "historial_eventos": [
                list(entrada)
                for entrada in juego.sistema_misiones._historial_eventos
            ],
            "companero": {
                "desbloqueado": juego.nino is not None,
                "sigue": juego.nino.sigue if juego.nino else True,
                "x": juego.nino.x if juego.nino else None,
                "y": juego.nino.y if juego.nino else None,
                "desaparicion": (
                    juego.nino.serializar_desaparicion()
                    if juego.nino else {}
                ),
            },
            "rock_interaction_count": min(
                30, max(0, juego.rock_interaction_count),
            ),
            "rock_cinematic_seen": juego.rock_cinematic_seen,
            "rock_fissure_revealed": juego.rock_fissure_revealed,
            "mascara_secuencia_progreso": juego.mascara_secuencia_progreso,
            "bibliotecario_visitas": juego.bibliotecario_visitas,
            "rock_test_access_unlocked": juego.rock_test_access_unlocked,
            "test_completion_unlocked": False,
            "all_content_granted": juego.all_content_granted,
            "official_world6_unlocked": juego.official_world6_unlocked,
            "official_world7_unlocked": juego.official_world7_unlocked,
            "official_world8_unlocked": juego.official_world8_unlocked,
            "final_world_unlocked": juego.official_world7_unlocked,
            "final_castle_unlocked": juego.official_world7_unlocked,
            "test_mode": juego.modo_prueba,
            "en_sala_castillo": juego.en_sala_castillo,
            "posicion_regreso_castillo": (
                list(juego.posicion_regreso_castillo)
                if juego.posicion_regreso_castillo is not None
                else None
            ),
            "progreso_porcentaje": juego.progreso_porcentaje,
            "progreso_normal_porcentaje": juego.progreso_normal_porcentaje,
            "sectores_visitados": [
                list(sector) for sector in juego._sectores_visitados
            ],
            "secretos_encontrados": [
                list(clave) for clave in juego.sistema_misiones._eventos_registrados
                if clave and clave[0] == "secreto"
            ],
        }

    @staticmethod
    def _serializar_mapa(mapa):
        return {
            "semilla": mapa._semilla,
            "cofres_abiertos": [
                cofre.id for cofre in mapa.cofres if cofre.abierto
            ],
            "cofres_ocultos": [
                cofre.id for cofre in mapa.cofres if cofre.oculto
            ],
            "objetos": {
                objeto.id: {
                    "recogido": objeto.recogido,
                    "oculto": objeto.oculto,
                }
                for objeto in mapa.objetos
            },
            "enemigos_derrotados": [
                enemigo.id for enemigo in mapa.enemigos if enemigo.derrotado
            ],
            "secretos": (
                {
                    "interacciones": mapa.elemento_secreto.interacciones,
                    "recompensado": mapa.elemento_secreto.recompensado,
                }
                if mapa.elemento_secreto else None
            ),
            "castillo_desbloqueado": bool(
                mapa.castillo and mapa.castillo.desbloqueado
            ),
        }

    @staticmethod
    def _serializar_objeto(objeto):
        return {
            "nombre": objeto.nombre,
            "tipo": objeto.tipo,
            "damage": objeto.damage,
            "healing": objeto.healing,
            "attacks_per_second": objeto.attacks_per_second,
            "quantity": objeto.quantity,
            "descripcion": objeto.descripcion,
            "oculto": objeto.oculto,
            "recompensa_experiencia": objeto.recompensa_experiencia,
            "archivo_sprite": objeto.archivo_sprite,
            "defense": objeto.defense,
            "rareza": objeto.rareza,
            "bono_velocidad": objeto.bono_velocidad,
            "bono_vida": objeto.bono_vida,
            "bono_danio": objeto.bono_danio,
            "bono_experiencia": objeto.bono_experiencia,
            "bono_defensa": objeto.bono_defensa,
            "probabilidad_reflejo": objeto.probabilidad_reflejo,
            "bono_energia": objeto.bono_energia,
            "revivir_combate": objeto.revivir_combate,
            "bono_dialogo": objeto.bono_dialogo,
        }

    @staticmethod
    def _validar_datos(datos):
        if not isinstance(datos, dict):
            raise ValueError("La partida debe contener un objeto JSON.")
        version = datos.get("version", 1)
        if version not in (1, 2, 3, 4, 5, 6, GestorGuardado.VERSION):
            raise ValueError("La versión del archivo de guardado no es compatible.")

        jugador = datos.get("jugador")
        if not isinstance(jugador, dict):
            raise ValueError("La partida no contiene datos válidos del jugador.")
        inventario = jugador.setdefault("inventario", [])
        if not isinstance(inventario, list):
            raise ValueError("El inventario guardado no es válido.")
        entradas_validas = []
        for entrada in inventario:
            if not isinstance(entrada, dict) or not entrada.get("nombre"):
                logging.warning("Se omitió un objeto corrupto del guardado.")
                continue
            entrada.setdefault("tipo", "recurso")
            for campo, predeterminado in (
                ("damage", 0), ("healing", 0), ("attacks_per_second", 0),
                ("quantity", 1), ("descripcion", ""), ("oculto", False),
                ("recompensa_experiencia", 0), ("archivo_sprite", None),
                ("defense", 0), ("rareza", "Común"),
                ("bono_velocidad", 0.0), ("bono_vida", 0),
                ("bono_danio", 0.0), ("bono_experiencia", 0.0),
                ("bono_defensa", 0.0), ("probabilidad_reflejo", 0.0),
                ("bono_energia", 0), ("revivir_combate", False),
                ("bono_dialogo", 0.0),
            ):
                entrada.setdefault(campo, predeterminado)
            try:
                cantidad = int(entrada["quantity"])
                valores = (
                    float(entrada["damage"]),
                    float(entrada["healing"]),
                    float(entrada["attacks_per_second"]),
                    float(entrada["recompensa_experiencia"]),
                    float(entrada["defense"]),
                    float(entrada["bono_velocidad"]),
                    float(entrada["bono_vida"]),
                    float(entrada["bono_danio"]),
                    float(entrada["bono_experiencia"]),
                    float(entrada["bono_defensa"]),
                    float(entrada["probabilidad_reflejo"]),
                    float(entrada["bono_energia"]),
                    float(entrada["bono_dialogo"]),
                )
            except (TypeError, ValueError, OverflowError):
                logging.warning(
                    "Se omitió un objeto con valores inválidos del guardado: %s",
                    entrada["nombre"],
                )
                continue
            if cantidad < 0 or not all(math.isfinite(valor) for valor in valores):
                logging.warning(
                    "Se omitió un objeto con valores inválidos del guardado: %s",
                    entrada["nombre"],
                )
                continue
            if not isinstance(entrada["nombre"], str):
                continue
            entrada["tipo"] = (
                entrada["tipo"] if isinstance(entrada["tipo"], str)
                else "recurso"
            )
            entrada["damage"] = max(0, min(1_000_000, int(valores[0])))
            entrada["healing"] = max(0, min(1_000_000, int(valores[1])))
            entrada["attacks_per_second"] = max(
                0.0, min(20.0, valores[2]),
            )
            entrada["quantity"] = min(2_000_000_000, cantidad)
            entrada["descripcion"] = (
                entrada["descripcion"]
                if isinstance(entrada["descripcion"], str) else ""
            )
            entrada["oculto"] = bool(entrada["oculto"])
            entrada["recompensa_experiencia"] = max(
                0, min(2_000_000_000, int(valores[3])),
            )
            entrada["defense"] = max(0, min(90, int(valores[4])))
            entrada["rareza"] = (
                entrada["rareza"][:30]
                if isinstance(entrada["rareza"], str) else "Común"
            )
            entrada["bono_velocidad"] = max(0.0, min(5.0, valores[5]))
            entrada["bono_vida"] = max(0, min(1_000_000, int(valores[6])))
            entrada["bono_danio"] = max(0.0, min(5.0, valores[7]))
            entrada["bono_experiencia"] = max(0.0, min(5.0, valores[8]))
            entrada["bono_defensa"] = max(0.0, min(0.9, valores[9]))
            entrada["probabilidad_reflejo"] = max(
                0.0, min(1.0, valores[10]),
            )
            entrada["bono_energia"] = max(
                0, min(1_000_000, int(valores[11])),
            )
            entrada["revivir_combate"] = bool(entrada["revivir_combate"])
            entrada["bono_dialogo"] = max(0.0, min(1.0, valores[12]))
            sprite = entrada["archivo_sprite"]
            if (
                not isinstance(sprite, str)
                or "/" in sprite
                or "\\" in sprite
            ):
                entrada["archivo_sprite"] = None
            entradas_validas.append(entrada)
        jugador["inventario"] = entradas_validas
        jugador.setdefault("nombre", "Aventurero")
        for campo, predeterminado in (
            ("nivel", 1), ("experiencia", 0), ("experiencia_total", 0),
            ("vida", 100), ("vida_maxima", 100), ("energia", 50),
            ("arma_equipada", None), ("armadura_equipada", None),
            ("botas_equipadas", None), ("escudo_equipado", None),
            ("reliquia_equipada", None),
            ("vida_maxima_base", None), ("energia_maxima_base", 100),
            ("armaduras_desbloqueadas", []), ("armas_desbloqueadas", []),
            ("x", 100), ("y", 100),
        ):
            jugador.setdefault(campo, predeterminado)
        for campo in ("armaduras_desbloqueadas", "armas_desbloqueadas"):
            if not isinstance(jugador[campo], list):
                jugador[campo] = []
            jugador[campo] = [
                nombre for nombre in jugador[campo]
                if isinstance(nombre, str)
            ]
        for campo in (
            "arma_equipada", "armadura_equipada", "botas_equipadas",
            "escudo_equipado", "reliquia_equipada",
        ):
            if not isinstance(jugador[campo], str):
                jugador[campo] = None
        for campo, minimo, maximo in (
            ("nivel", 1, 1_000_000),
            ("experiencia", 0, 2_000_000_000),
            ("experiencia_total", 0, 2_000_000_000),
            ("vida", 0, 1_000_000),
            ("vida_maxima", 1, 1_000_000),
            ("energia", 0, 1_000_000),
            ("energia_maxima_base", 1, 1_000_000),
        ):
            try:
                valor = float(jugador[campo])
            except (TypeError, ValueError, OverflowError):
                valor = minimo
            if not math.isfinite(valor):
                valor = minimo
            jugador[campo] = max(minimo, min(maximo, int(valor)))
        try:
            vida_base = jugador["vida_maxima_base"]
            if vida_base is None:
                vida_base = jugador["vida_maxima"]
            vida_base = int(vida_base)
        except (TypeError, ValueError, OverflowError):
            vida_base = jugador["vida_maxima"]
        jugador["vida_maxima_base"] = max(1, min(1_000_000, vida_base))
        jugador["vida"] = min(jugador["vida"], jugador["vida_maxima"])
        for campo in ("x", "y"):
            try:
                valor = float(jugador[campo])
            except (TypeError, ValueError, OverflowError):
                valor = 100.0
            jugador[campo] = (
                max(-1_000_000, min(1_000_000, valor))
                if math.isfinite(valor) else 100.0
            )
        if not isinstance(jugador["nombre"], str):
            jugador["nombre"] = "Aventurero"
        jugador["nombre"] = jugador["nombre"][:20] or "Aventurero"

        try:
            mundo_actual = int(datos.get("mundo_actual", 1))
        except (TypeError, ValueError, OverflowError):
            mundo_actual = 1
        if mundo_actual not in range(1, 9):
            logging.warning(
                "El mundo actual guardado no existe; se cargará el mundo inicial.",
            )
            mundo_actual = 1
        datos["mundo_actual"] = mundo_actual

        mapas = datos.setdefault("mapas", {})
        if not isinstance(mapas, dict):
            logging.warning("Se ignoró la lista de mapas corrupta del guardado.")
            mapas = {}
        mapas_validos = {}
        for mundo_id, estado in mapas.items():
            try:
                clave = str(int(mundo_id))
            except (TypeError, ValueError, OverflowError):
                continue
            if clave not in {str(indice) for indice in range(1, 9)}:
                continue
            if not isinstance(estado, dict):
                continue
            try:
                semilla = int(estado.get("semilla", 0))
            except (TypeError, ValueError, OverflowError):
                continue
            estado["semilla"] = semilla
            for campo in (
                "cofres_abiertos", "cofres_ocultos",
                "enemigos_derrotados",
            ):
                valor = estado.setdefault(campo, [])
                estado[campo] = (
                    [elemento for elemento in valor if isinstance(elemento, str)]
                    if isinstance(valor, list) else []
                )
            objetos = estado.setdefault("objetos", {})
            estado["objetos"] = objetos if isinstance(objetos, dict) else {}
            secretos = estado.get("secretos")
            if isinstance(secretos, dict):
                try:
                    secretos["interacciones"] = max(
                        0, min(2_000_000_000, int(secretos.get("interacciones", 0))),
                    )
                except (TypeError, ValueError, OverflowError):
                    secretos = None
            estado["secretos"] = secretos if isinstance(secretos, dict) else None
            mapas_validos[clave] = estado
        if "1" not in mapas_validos:
            mapas_validos["1"] = {"semilla": 0}
        datos["mapas"] = mapas_validos

        for campo, predeterminado in (
            ("mundos_visitados", [1]), ("mundos_descubiertos", [1]),
            ("mundos_desbloqueados", [1, 2, 3, 4, 5, 6]),
            ("eventos_registrados", []), ("npcs_conocidos", []),
            ("cofres_abiertos", []), ("sectores_visitados", []),
            ("secretos_encontrados", []),
        ):
            valor = datos.setdefault(campo, predeterminado)
            if not isinstance(valor, list):
                datos[campo] = predeterminado
        for campo in ("misiones", "posiciones_mundo"):
            valor = datos.setdefault(campo, {})
            if not isinstance(valor, dict):
                datos[campo] = {}
        posicion_regreso_castillo = datos.get("posicion_regreso_castillo")
        if isinstance(posicion_regreso_castillo, (list, tuple)) \
                and len(posicion_regreso_castillo) == 2:
            try:
                x, y = map(float, posicion_regreso_castillo)
            except (TypeError, ValueError, OverflowError):
                posicion_regreso_castillo = None
            else:
                posicion_regreso_castillo = (
                    [
                        max(-1_000_000, min(1_000_000, x)),
                        max(-1_000_000, min(1_000_000, y)),
                    ]
                    if math.isfinite(x) and math.isfinite(y) else None
                )
        else:
            posicion_regreso_castillo = None
        datos["posicion_regreso_castillo"] = posicion_regreso_castillo
        datos["en_sala_castillo"] = datos.get("en_sala_castillo", False) is True
        posiciones_validas = {}
        for mundo_id, posicion in datos["posiciones_mundo"].items():
            try:
                mundo = int(mundo_id)
                x, y = float(posicion[0]), float(posicion[1])
            except (TypeError, ValueError, IndexError, OverflowError):
                continue
            if mundo in range(1, 9) and math.isfinite(x) and math.isfinite(y):
                posiciones_validas[str(mundo)] = [
                    max(-1_000_000, min(1_000_000, x)),
                    max(-1_000_000, min(1_000_000, y)),
                ]
        datos["posiciones_mundo"] = posiciones_validas
        datos["misiones"] = {
            str(clave): estado
            for clave, estado in datos["misiones"].items()
            if isinstance(estado, dict)
        }
        datos.setdefault("companero", {})
        if not isinstance(datos["companero"], dict):
            datos["companero"] = {}
        datos.setdefault("test_world_state", None)
        datos.setdefault("test_world_seed", None)
        if not isinstance(datos["test_world_state"], dict):
            datos["test_world_state"] = None
        elif datos["test_world_state"].get("secretos") is not None \
                and not isinstance(datos["test_world_state"]["secretos"], dict):
            datos["test_world_state"]["secretos"] = None
        if datos["test_world_state"] is not None:
            for campo in (
                "cofres_abiertos", "cofres_ocultos", "enemigos_derrotados",
            ):
                valor = datos["test_world_state"].get(campo, [])
                datos["test_world_state"][campo] = (
                    [elemento for elemento in valor if isinstance(elemento, str)]
                    if isinstance(valor, list) else []
                )
            objetos = datos["test_world_state"].get("objetos", {})
            datos["test_world_state"]["objetos"] = (
                objetos if isinstance(objetos, dict) else {}
            )
            secretos = datos["test_world_state"].get("secretos")
            if secretos is not None:
                try:
                    secretos["interacciones"] = max(
                        0, min(2_000_000_000, int(secretos.get("interacciones", 0))),
                    )
                except (AttributeError, TypeError, ValueError, OverflowError):
                    datos["test_world_state"]["secretos"] = None
        if datos["test_world_seed"] is not None:
            try:
                datos["test_world_seed"] = int(datos["test_world_seed"])
            except (TypeError, ValueError, OverflowError):
                datos["test_world_seed"] = None
        mundos_prueba = datos.get("test_worlds", {})
        if not isinstance(mundos_prueba, dict):
            mundos_prueba = {}
        mundos_prueba_validos = {}
        for mundo, entrada in mundos_prueba.items():
            if str(mundo) not in {"7", "8"} or not isinstance(entrada, dict):
                continue
            estado = entrada.get("estado")
            if not isinstance(estado, dict):
                continue
            try:
                semilla = int(entrada.get("semilla", estado.get("semilla", 0)))
            except (TypeError, ValueError, OverflowError):
                continue
            estado["semilla"] = semilla
            for campo in (
                "cofres_abiertos", "cofres_ocultos",
                "enemigos_derrotados",
            ):
                valor = estado.get(campo, [])
                estado[campo] = (
                    [elemento for elemento in valor if isinstance(elemento, str)]
                    if isinstance(valor, list) else []
                )
            objetos = estado.get("objetos", {})
            estado["objetos"] = objetos if isinstance(objetos, dict) else {}
            secretos = estado.get("secretos")
            if isinstance(secretos, dict):
                try:
                    secretos["interacciones"] = max(
                        0, min(
                            2_000_000_000,
                            int(secretos.get("interacciones", 0)),
                        ),
                    )
                except (TypeError, ValueError, OverflowError):
                    secretos = None
            estado["secretos"] = secretos if isinstance(secretos, dict) else None
            mundos_prueba_validos[str(mundo)] = {
                "semilla": semilla,
                "estado": estado,
            }
        datos["test_worlds"] = mundos_prueba_validos
        for campo in (
            "rock_interaction_count", "completed_npc_missions",
            "progreso_porcentaje", "progreso_normal_porcentaje",
        ):
            if campo == "progreso_normal_porcentaje" and campo not in datos:
                try:
                    interacciones_antiguas = int(
                        datos.get("rock_interaction_count", 0),
                    )
                except (TypeError, ValueError, OverflowError):
                    interacciones_antiguas = 0
                acceso_roca_antiguo = (
                    datos.get("rock_test_access_unlocked", False)
                    or datos.get("test_completion_unlocked", False)
                    or datos.get("test_mode", False)
                    or interacciones_antiguas >= 25
                )
                datos[campo] = (
                    0 if acceso_roca_antiguo
                    else datos.get("progreso_porcentaje", 0)
                )
            try:
                value = float(datos.get(campo, 0))
            except (TypeError, ValueError, OverflowError):
                value = 0
            if not math.isfinite(value):
                value = 0
            datos[campo] = max(0, value)
        datos["completed_npc_missions"] = int(
            min(2_000_000_000, datos["completed_npc_missions"]),
        )
        datos["progreso_porcentaje"] = min(100, datos["progreso_porcentaje"])
        datos["progreso_normal_porcentaje"] = min(
            100, datos["progreso_normal_porcentaje"],
        )
        if "official_world7_unlocked" not in datos:
            datos["official_world7_unlocked"] = bool(
                datos.get("final_world_unlocked", False)
                and datos["progreso_normal_porcentaje"] >= 100
            )
        if "official_world8_unlocked" not in datos:
            datos["official_world8_unlocked"] = False
        if "rock_test_access_unlocked" not in datos:
            datos["rock_test_access_unlocked"] = (
                25 <= datos["rock_interaction_count"] < 30
            )
        datos["test_completion_unlocked"] = False
        for campo in (
            "rock_test_access_unlocked", "test_completion_unlocked",
            "all_content_granted", "official_world6_unlocked",
            "official_world7_unlocked", "official_world8_unlocked",
            "rock_cinematic_seen", "rock_fissure_revealed",
            "final_world_unlocked",
            "final_castle_unlocked", "test_mode",
        ):
            datos[campo] = datos.get(campo, False) is True
        datos["rock_interaction_count"] = min(
            30, max(0, int(datos["rock_interaction_count"])),
        )
        try:
            progreso_mascara = int(
                datos.get("mascara_secuencia_progreso", 0),
            )
        except (TypeError, ValueError, OverflowError):
            progreso_mascara = 0
        datos["mascara_secuencia_progreso"] = max(
            0, min(3, progreso_mascara),
        )
        try:
            visitas_bibliotecario = int(
                datos.get("bibliotecario_visitas", 0),
            )
        except (TypeError, ValueError, OverflowError):
            visitas_bibliotecario = 0
        datos["bibliotecario_visitas"] = max(
            0, min(4, visitas_bibliotecario),
        )
        datos["rock_test_access_unlocked"] = (
            25 <= datos["rock_interaction_count"] < 30
        )
        datos["official_world7_unlocked"] = bool(
            datos["official_world7_unlocked"]
            and datos["progreso_normal_porcentaje"] >= 100
        )
        datos["official_world8_unlocked"] = bool(
            datos["official_world8_unlocked"]
            and datos["official_world7_unlocked"]
        )
        for campo in ("mundos_visitados", "mundos_descubiertos", "mundos_desbloqueados"):
            mundos_validos = set()
            for mundo in datos[campo]:
                try:
                    mundo = int(mundo)
                except (TypeError, ValueError, OverflowError):
                    continue
                if mundo in range(1, 9):
                    mundos_validos.add(mundo)
            datos[campo] = sorted(mundos_validos)
        for campo in ("mundos_visitados", "mundos_descubiertos", "mundos_desbloqueados"):
            if 1 not in datos[campo]:
                datos[campo].append(1)
        for campo in ("npcs_conocidos", "cofres_abiertos"):
            datos[campo] = [
                valor for valor in datos[campo] if isinstance(valor, str)
            ]
        misiones_validas = {}
        for identificador, estado in datos["misiones"].items():
            try:
                progreso = int(estado.get("progreso", 0))
            except (TypeError, ValueError, OverflowError):
                progreso = 0
            estado["progreso"] = max(0, min(2_000_000_000, progreso))
            for campo in ("activa", "completada", "recompensa_entregada"):
                estado[campo] = estado.get(campo, False) is True
            misiones_validas[identificador] = estado
        datos["misiones"] = misiones_validas
        companero = datos["companero"]
        companero["desbloqueado"] = companero.get("desbloqueado", False) is True
        companero["sigue"] = companero.get("sigue", True) is True
        desaparicion = companero.get("desaparicion", {})
        if not isinstance(desaparicion, dict):
            desaparicion = {}
        desaparicion["desaparecido"] = (
            desaparicion.get("desaparecido", False) is True
        )
        for campo, limite in (
            ("desapariciones", 2_000_000_000),
            ("regreso_restante_ms", 15_000),
            ("proxima_desaparicion_ms", 300_000),
        ):
            predeterminado = (
                120_000 if campo == "proxima_desaparicion_ms" else 0
            )
            try:
                valor = int(desaparicion.get(campo, predeterminado))
            except (TypeError, ValueError, OverflowError):
                valor = predeterminado
            desaparicion[campo] = max(0, min(limite, valor))
        companero["desaparicion"] = desaparicion
        for campo in ("x", "y"):
            try:
                valor = float(companero[campo])
            except (KeyError, TypeError, ValueError, OverflowError):
                valor = None
            companero[campo] = (
                max(-1_000_000, min(1_000_000, valor))
                if valor is not None and math.isfinite(valor) else None
            )
        acceso_prueba_valido = (
            datos["test_mode"]
            and datos["rock_test_access_unlocked"]
            and 25 <= datos["rock_interaction_count"] < 30
            and datos["mundo_actual"] in (7, 8)
        )
        acceso_oficial_valido = (
            datos["mundo_actual"] == 7
            and datos["official_world7_unlocked"]
            and datos["progreso_normal_porcentaje"] >= 100
        ) or (
            datos["mundo_actual"] == 8
            and datos["official_world8_unlocked"]
        )
        if datos["mundo_actual"] in (7, 8) and not (
            acceso_prueba_valido or acceso_oficial_valido
        ):
            logging.warning(
                "El mundo final guardado no tiene un acceso válido; "
                "se cargará el mundo inicial.",
            )
            datos["mundo_actual"] = 1
        datos.setdefault("all_content_granted", False)
        datos["version"] = GestorGuardado.VERSION
        return datos

    @staticmethod
    def _restaurar(juego, datos):
        jugador_datos = datos["jugador"]
        jugador = juego.jugador
        jugador.nombre = str(jugador_datos["nombre"])[:20] or "Aventurero"
        jugador.nivel = max(1, int(jugador_datos["nivel"]))
        jugador.experiencia = max(0, int(jugador_datos["experiencia"]))
        jugador.experiencia_total = max(0, int(jugador_datos["experiencia_total"]))
        jugador.experiencia_necesaria = jugador.sistema_niveles.requisito_para(
            jugador.nivel,
        )
        jugador.inventario = jugador.inventario.__class__()
        for entrada in jugador_datos["inventario"]:
            archivo_sprite = SPRITES_POR_NOMBRE.get(
                entrada["nombre"],
                entrada.get("archivo_sprite"),
            )
            jugador.inventario.agregar(Objeto(
                -1, -1, entrada["nombre"], entrada["tipo"],
                archivo_sprite=archivo_sprite,
                damage=entrada["damage"],
                healing=entrada["healing"],
                attacks_per_second=entrada["attacks_per_second"],
                quantity=entrada["quantity"],
                descripcion=entrada["descripcion"],
                oculto=entrada["oculto"],
                recompensa_experiencia=entrada["recompensa_experiencia"],
                defense=entrada.get("defense", 0),
                rareza=entrada.get("rareza", "Común"),
                bono_velocidad=entrada.get("bono_velocidad", 0.0),
                bono_vida=entrada.get("bono_vida", 0),
                bono_danio=entrada.get("bono_danio", 0.0),
                bono_experiencia=entrada.get("bono_experiencia", 0.0),
                bono_defensa=entrada.get("bono_defensa", 0.0),
                probabilidad_reflejo=entrada.get(
                    "probabilidad_reflejo", 0.0,
                ),
                bono_energia=entrada.get("bono_energia", 0),
                revivir_combate=entrada.get("revivir_combate", False),
                bono_dialogo=entrada.get("bono_dialogo", 0.0),
            ))
        armas = jugador.inventario.armas
        arma_nombre = jugador_datos.get("arma_equipada")
        jugador.arma_equipada = next(
            (arma for arma in armas if arma.nombre == arma_nombre),
            armas[0] if armas else None,
        )
        nombres_armadura = {
            armadura.nombre for armadura in jugador.inventario.armaduras
        }
        jugador.armadura_equipada = (
            jugador_datos.get("armadura_equipada")
            if jugador_datos.get("armadura_equipada") in nombres_armadura
            else None
        )
        nombres_botas = {objeto.nombre for objeto in jugador.inventario.botas}
        nombres_escudos = {
            objeto.nombre for objeto in jugador.inventario.escudos
        }
        nombres_reliquias = {
            objeto.nombre for objeto in jugador.inventario.reliquias
        }
        jugador.botas_equipadas = (
            jugador_datos.get("botas_equipadas")
            if jugador_datos.get("botas_equipadas") in nombres_botas else None
        )
        jugador.escudo_equipado = (
            jugador_datos.get("escudo_equipado")
            if jugador_datos.get("escudo_equipado") in nombres_escudos else None
        )
        jugador.reliquia_equipada = (
            jugador_datos.get("reliquia_equipada")
            if jugador_datos.get("reliquia_equipada") in nombres_reliquias
            else None
        )
        jugador._vida_maxima_base = max(
            1, int(jugador_datos["vida_maxima_base"]),
        )
        jugador._energia_maxima_base = max(
            1, int(jugador_datos["energia_maxima_base"]),
        )
        jugador.vida = max(
            0, min(jugador.vida_maxima, int(jugador_datos["vida"])),
        )
        jugador.energia = max(
            0, min(jugador.energia_maxima, int(jugador_datos["energia"])),
        )
        jugador.armaduras_desbloqueadas = sorted(
            nombres_armadura
            | set(jugador_datos.get("armaduras_desbloqueadas", ()))
        )
        jugador.armas_desbloqueadas = list(
            nombre
            for nombre in jugador_datos.get(
                "armas_desbloqueadas",
                [arma.nombre for arma in jugador.inventario.armas],
            )
            if isinstance(nombre, str)
            and any(arma.nombre == nombre for arma in jugador.inventario.armas)
        )

        mapas_datos = datos["mapas"]
        juego.mundos.mundos.clear()
        for mundo_id_texto, estado in mapas_datos.items():
            mundo_id = int(mundo_id_texto)
            mapa = juego.mundos.obtener(mundo_id, semilla=estado["semilla"])
            GestorGuardado._restaurar_mapa(mapa, estado)
        mundo_actual = int(datos["mundo_actual"])
        juego.mundos.mundo_actual_id = mundo_actual
        juego.mundos.modo_prueba = bool(
            datos.get("test_mode", False) and mundo_actual in (7, 8),
        )
        juego.en_sala_castillo = False
        juego.posicion_regreso_castillo = None
        juego.mundos._mapa_prueba = None
        juego.mundos._mapas_prueba = {}
        from mapa import Mapa

        for mundo_id_texto, entrada in datos.get("test_worlds", {}).items():
            mundo_id = int(mundo_id_texto)
            mapa_prueba = Mapa(
                mundo_id=mundo_id, semilla=entrada["semilla"],
            )
            GestorGuardado._restaurar_mapa(mapa_prueba, entrada["estado"])
            juego.mundos._mapas_prueba[mundo_id] = mapa_prueba
        if juego.mundos.modo_prueba:
            juego.mundos._mapa_prueba = juego.mundos._mapas_prueba.get(
                mundo_actual,
            )
            if juego.mundos._mapa_prueba is None:
                juego.mundos._mapa_prueba = Mapa(
                    mundo_id=mundo_actual,
                    semilla=datos.get("test_world_seed"),
                )
                if datos.get("test_world_state"):
                    GestorGuardado._restaurar_mapa(
                        juego.mundos._mapa_prueba,
                        datos["test_world_state"],
                    )
                juego.mundos._mapas_prueba[mundo_actual] = (
                    juego.mundos._mapa_prueba
                )
        juego.mapa = juego.mundos.actual
        # El mapa trabaja con píxeles enteros: con decimales el juego se cierra.
        jugador.x = round(float(jugador_datos["x"]))
        jugador.y = round(float(jugador_datos["y"]))
        jugador.spawn_x = jugador.x
        jugador.spawn_y = jugador.y
        juego.mundos.posiciones = {
            int(k): (round(float(v[0])), round(float(v[1])))
            for k, v in datos.get("posiciones_mundo", {}).items()
        }
        juego.mundos.mundos_visitados = set(datos.get("mundos_visitados", (1,)))
        juego.mundos.mundos_visitados.add(1)
        juego.mundos.mundos_desbloqueados = set(
            datos.get("mundos_desbloqueados", (1, 2, 3, 4, 5, 6)),
        )
        if not datos.get("official_world7_unlocked", False):
            juego.mundos.mundos_desbloqueados.discard(7)
        if not datos.get("official_world8_unlocked", False):
            juego.mundos.mundos_desbloqueados.discard(8)

        juego.sistema_misiones = SistemaMisiones(jugador)
        for mapa in juego.mundos.mundos.values():
            for mision in mapa.misiones:
                juego.sistema_misiones.registrar(mision)
            for npc in mapa.npcs:
                for mision in npc.misiones:
                    juego.sistema_misiones.registrar(mision)
        for identificador, estado in datos.get("misiones", {}).items():
            mision = juego.sistema_misiones.misiones.get(identificador)
            if mision is None:
                continue
            mision.progreso = min(
                mision.progreso_requerido,
                max(0, int(estado.get("progreso", 0))),
            )
            mision.completada = bool(estado.get("completada", False))
            mision.activa = bool(estado.get("activa", False)) and not mision.completada
            mision.recompensa_entregada = bool(
                estado.get("recompensa_entregada", mision.completada),
            )
        juego.sistema_misiones.completed_npc_missions = max(
            0, int(datos.get("completed_npc_missions", 0)),
        )
        juego.sistema_misiones.npcs_conocidos = set(
            datos.get("npcs_conocidos", ()),
        )
        juego.sistema_misiones.cofres_abiertos = set(
            datos.get("cofres_abiertos", ()),
        )
        juego.sistema_misiones._eventos_registrados = {
            _hacer_hashable(clave)
            for clave in datos.get("eventos_registrados", ())
        }
        juego.sistema_misiones.mundos_descubiertos = set(
            datos.get("mundos_descubiertos", (1,)),
        )
        historial = _leer_historial(datos.get("historial_eventos"))
        if historial is None:
            historial = _reconstruir_historial(
                juego.sistema_misiones._eventos_registrados,
                juego.mundos.mundos,
            )
        juego.sistema_misiones._historial_eventos = historial
        juego.sistema_misiones.reparar_progreso()

        companero = datos.get("companero", {})
        juego.nino = None
        if (
            companero.get("desbloqueado")
            and juego.sistema_misiones.completed_npc_missions >= 5
        ):
            from companero import NinoCompanero

            juego.nino = NinoCompanero(jugador.x, jugador.y)
            juego.nino.sigue = bool(companero.get("sigue", True))
            if companero.get("x") is not None and companero.get("y") is not None:
                juego.nino.x = float(companero["x"])
                juego.nino.y = float(companero["y"])
            juego.nino.restaurar_desaparicion(
                companero.get("desaparicion", {}),
            )
        juego.rock_interaction_count = min(
            30, max(0, int(datos.get("rock_interaction_count", 0))),
        )
        juego.rock_test_access_unlocked = (
            25 <= juego.rock_interaction_count < 30
        )
        juego.rock_cinematic_seen = datos.get("rock_cinematic_seen", False)
        juego.rock_fissure_revealed = datos.get(
            "rock_fissure_revealed", False,
        )
        tiene_mascara = any(
            objeto.nombre == "Máscara Antigua"
            for objeto in jugador.inventario.reliquias
        )
        juego.mascara_secuencia_progreso = (
            4 if tiene_mascara
            else int(datos.get("mascara_secuencia_progreso", 0))
        )
        juego.bibliotecario_visitas = int(
            datos.get("bibliotecario_visitas", 0),
        )
        juego._sincronizar_bibliotecario()
        juego.test_completion_unlocked = False
        juego.all_content_granted = bool(
            datos.get("all_content_granted", False),
        )
        juego.official_world6_unlocked = bool(
            datos.get("official_world6_unlocked", False),
        )
        juego.official_world7_unlocked = bool(
            datos.get(
                "official_world7_unlocked",
                juego.official_world6_unlocked,
            ),
        )
        juego.official_world8_unlocked = bool(
            datos.get("official_world8_unlocked", False),
        )
        juego.progreso_normal_porcentaje = float(
            datos.get("progreso_normal_porcentaje", 0),
        )
        juego.progreso_porcentaje = float(
            datos.get("progreso_porcentaje", 0),
        )
        juego.official_world7_unlocked = bool(
            juego.official_world7_unlocked
            and juego.progreso_normal_porcentaje >= 100
        )
        juego.official_world8_unlocked = bool(
            juego.official_world8_unlocked
            and juego.official_world7_unlocked
        )
        if juego.official_world7_unlocked:
            juego.mundos.mundos_desbloqueados.add(7)
        if juego.official_world8_unlocked:
            juego.mundos.mundos_desbloqueados.add(8)
        juego.modo_prueba = juego.mundos.modo_prueba
        juego._sectores_visitados = {
            _hacer_hashable(sector)
            for sector in datos.get("sectores_visitados", ())
            if isinstance(sector, (list, tuple))
        }
        salas = datos.get("salas_reclamadas", [])
        juego.salas_reclamadas = {
            mundo for mundo in salas
            if isinstance(mundo, int) and 1 <= mundo <= 6
        } if isinstance(salas, list) else set()
        juego.diario_abierto = False
        juego.pantalla_nombre = False
        pygame.key.stop_text_input()
        juego.sistema_misiones.jugador = jugador
        jugador.sistema_misiones = juego.sistema_misiones
        if hasattr(juego.music_manager, "play"):
            juego.music_manager.play(juego.mundos.MUSICAS[mundo_actual])
        if juego.rock_test_access_unlocked:
            juego._crear_portal_prueba()
        if juego.mundos.modo_prueba and mundo_actual == 7:
            juego._crear_portal_prueba_mundo8()
        elif juego.mundos.modo_prueba and mundo_actual == 8:
            juego._crear_portal_prueba_regreso()
        if juego.official_world7_unlocked:
            juego._crear_portal_oficial_final()
        if juego.official_world8_unlocked:
            juego._crear_portal_mundo8()
        juego._actualizar_porcentaje()

        mapa_actual = juego.mapa
        juego.en_sala_castillo = False
        juego.posicion_regreso_castillo = None
        regreso = datos.get("posicion_regreso_castillo")
        if (
            datos.get("en_sala_castillo", False)
            and mundo_actual in range(1, 7)
            and regreso is not None
            and mapa_actual.castillo is not None
        ):
            completadas, total = juego._progreso_misiones_regulares(
                mundo_actual,
            )
            if completadas == total:
                juego.en_sala_castillo = True
                juego.posicion_regreso_castillo = (
                    round(float(regreso[0])), round(float(regreso[1])),
                )
                mapa_actual.castillo.desbloquear()
                jugador.spawn_x, jugador.spawn_y = (
                    juego.posicion_regreso_castillo
                )
            else:
                jugador.x, jugador.y = (
                    round(float(regreso[0])), round(float(regreso[1])),
                )
                jugador.spawn_x, jugador.spawn_y = jugador.x, jugador.y
        caja_jugador = pygame.Rect(
            round(jugador.x), round(jugador.y),
            jugador.ancho, jugador.alto,
        )
        if not juego.en_sala_castillo and mapa_actual.colisiona_rect(caja_jugador):
            jugador.x, jugador.y = juego.mundos._posicion_segura_cerca(
                mapa_actual.puerta.x, mapa_actual.puerta.y, mapa_actual,
            )
            jugador.spawn_x, jugador.spawn_y = jugador.x, jugador.y

    @staticmethod
    def _restaurar_mapa(mapa, estado):
        cofres_abiertos = set(estado.get("cofres_abiertos", ()))
        cofres_ocultos = set(estado.get("cofres_ocultos", ()))
        for cofre in mapa.cofres:
            if cofre.id in cofres_abiertos:
                cofre.abierto = True
                cofre.recogido = True
            cofre.oculto = (
                cofre.id in cofres_ocultos or getattr(cofre, "en_casa", False)
            )

        enemigos_derrotados = set(estado.get("enemigos_derrotados", ()))
        for enemigo in mapa.enemigos:
            if enemigo.id in enemigos_derrotados:
                enemigo.derrotado = True
                enemigo.vida = 0
                enemigo.recompensa_entregada = True
        jefe_derrotado = bool(
            mapa.castillo and mapa.castillo.jefe
            and mapa.castillo.jefe.derrotado
        )
        for cofre in mapa.cofres:
            if getattr(cofre, "revelar_solo_jefe", False):
                cofre.oculto = not jefe_derrotado

        secreto = estado.get("secretos")
        if secreto and mapa.elemento_secreto:
            mapa.elemento_secreto.interacciones = max(
                0, int(secreto.get("interacciones", 0)),
            )
            mapa.elemento_secreto.recompensado = bool(
                secreto.get("recompensado", False),
            )

        if mapa.castillo is not None:
            if estado.get("castillo_desbloqueado"):
                mapa.castillo.desbloquear()
            elif mapa.mundo_id in range(1, 7):
                mapa.castillo.bloquear()
            else:
                mapa.actualizar_estado_castillo()
            mapa.castillo.mensaje_desbloqueo_mostrado = (
                mapa.castillo.desbloqueado
            )
            mapa.castillo.mensaje_victoria_mostrado = bool(
                mapa.castillo.jefe and mapa.castillo.jefe.derrotado
            )

        objetos_anteriores = estado.get("objetos", {})
        if not isinstance(objetos_anteriores, dict) or not objetos_anteriores:
            return
        cofres_objeto = sorted(
            (
                cofre for cofre in mapa.cofres
                if cofre.id.startswith(f"mundo_{mapa.mundo_id}_objeto_")
            ),
            key=lambda cofre: cofre.id,
        )
        indices_anteriores = sorted(
            (
                (int(identificador.rsplit("_", 1)[-1]), valor)
                for identificador, valor in objetos_anteriores.items()
                if isinstance(identificador, str)
                and identificador.startswith(f"mundo_{mapa.mundo_id}_objeto_")
                and identificador.rsplit("_", 1)[-1].isdigit()
                and isinstance(valor, dict)
            ),
            key=lambda entrada: entrada[0],
        )
        for cofre, (_, valor) in zip(
            cofres_objeto, indices_anteriores[-len(cofres_objeto):],
        ):
            if valor.get("recogido"):
                cofre.abierto = True
                cofre.recogido = True
            else:
                cofre.oculto = bool(valor.get("oculto", True))


def _leer_historial(entradas):
    """Devuelve el historial guardado, o None si la partida no lo tiene."""
    if not isinstance(entradas, list):
        return None
    historial = []
    for entrada in entradas:
        try:
            tipo, mundo_id, cantidad, objetivo, evento_id = entrada
            historial.append((
                str(tipo),
                None if mundo_id is None else int(mundo_id),
                max(1, int(cantidad)),
                _hacer_hashable(objetivo),
                _hacer_hashable(evento_id),
            ))
        except (TypeError, ValueError, OverflowError):
            continue
    return historial


def _reconstruir_historial(eventos, mapas):
    """Recupera el historial de partidas antiguas a partir de sus eventos."""
    cantidades = {}
    roles = {}
    for mapa in mapas.values():
        for cofre in mapa.cofres:
            for objeto in cofre.contenido:
                cantidades[(cofre.id, objeto.nombre)] = objeto.quantity
        for npc in mapa.npcs:
            roles[npc.id] = npc.rol or npc.id

    historial = []
    for tipo, mundo_id, evento_id in eventos:
        if evento_id is None:
            continue
        cantidad, objetivo = 1, None
        compuesto = isinstance(evento_id, tuple) and len(evento_id) == 2
        if tipo == "recolectar" and compuesto:
            objetivo = evento_id[1]
            cantidad = cantidades.get(evento_id, 1)
        elif tipo in ("enemigo", "jefe", "guardianes"):
            enemigo = TIPOS_ENEMIGOS.get(str(evento_id).rsplit("_", 1)[0])
            objetivo = enemigo.categoria if enemigo else None
        elif tipo in ("hablar", "comercio") and compuesto:
            objetivo = roles.get(evento_id[0], evento_id[0])
        elif tipo in ("anomalia", "objeto_distorsionado", "pieza"):
            objetivo = tipo
        historial.append((tipo, mundo_id, cantidad, objetivo, evento_id))
    return historial


def _hacer_hashable(valor):
    if isinstance(valor, list):
        return tuple(_hacer_hashable(elemento) for elemento in valor)
    if isinstance(valor, dict):
        return tuple(sorted(
            (_hacer_hashable(clave), _hacer_hashable(elemento))
            for clave, elemento in valor.items()
        ))
    return valor
