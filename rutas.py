import os
from pathlib import Path
import shutil
import sys


NOMBRE_APLICACION = "MiJuego"
NOMBRE_GUARDADO = "partida_guardada.json"


def ruta_recurso(*partes):
    raiz = Path(
        getattr(sys, "_MEIPASS", Path(__file__).resolve().parent),
    )
    return raiz.joinpath(*partes)


def ruta_datos_usuario():
    if os.name == "nt":
        directorio = Path(
            os.environ.get("APPDATA")
            or Path.home() / "AppData" / "Roaming",
        )
    else:
        directorio = Path(
            os.environ.get("XDG_DATA_HOME")
            or Path.home() / ".local" / "share",
        )
    return directorio / NOMBRE_APLICACION


def migrar_guardado_anterior(destino):
    destino = Path(destino)
    if destino.exists():
        return

    if getattr(sys, "frozen", False):
        origenes = [
            Path(sys.executable).resolve().parent / NOMBRE_GUARDADO,
        ]
        raiz_empaquetada = Path(
            getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent),
        ).resolve()
        if raiz_empaquetada.name == "_internal" \
                and len(raiz_empaquetada.parents) >= 3:
            raiz_proyecto = raiz_empaquetada.parents[2]
            if (
                (raiz_proyecto / "main.py").is_file()
                and (raiz_proyecto / "imagenes").is_dir()
            ):
                origenes.append(raiz_proyecto / NOMBRE_GUARDADO)
    else:
        origenes = [
            Path(__file__).resolve().parent / NOMBRE_GUARDADO,
        ]

    for origen in origenes:
        if origen.is_file() and origen.resolve() != destino.resolve():
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, destino)
            return
