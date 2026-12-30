"""Preferencias del jugador (volumen), guardadas aparte de la partida."""
import json
import logging

from rutas import ruta_datos_usuario

PREDETERMINADOS = {"musica": 0.6, "efectos": 0.7}


def _ruta():
    return ruta_datos_usuario() / "ajustes.json"


def cargar():
    ajustes = dict(PREDETERMINADOS)
    try:
        datos = json.loads(_ruta().read_text(encoding="utf-8"))
        for clave in ajustes:
            ajustes[clave] = max(0.0, min(1.0, float(datos[clave])))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return ajustes


def guardar(ajustes):
    try:
        _ruta().parent.mkdir(parents=True, exist_ok=True)
        _ruta().write_text(json.dumps(ajustes), encoding="utf-8")
    except OSError:
        logging.exception("No se pudieron guardar los ajustes.")
