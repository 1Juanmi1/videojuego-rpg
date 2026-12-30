# Videojuego RPG

Mi primer videojuego: un RPG de exploración en 2D hecho con Python y pygame.
Ocho mundos, misiones, combates en tiempo real, cofres, casas, castillos,
un compañero y una roca muy sospechosa.

## Cómo jugar

```bash
pip install pygame==2.6.1
python main.py
```

| Tecla | Acción |
|---|---|
| W A S D | Moverse |
| E | Interactuar |
| SPACE | Atacar (mantener) |
| F / SHIFT | Golpe cargado / esquivar |
| Q, 1-5 | Cambiar de arma |
| B | Comer una baya |
| I / G / J | Inventario / equipo / diario |
| P | El niño sigue o espera |
| ESC | Pausa (volumen, guardar, salir) |
| F5 / F9 | Guardar / cargar |

## Desarrollo

```bash
pip install pytest
python -m pytest
```

Las pruebas usan una carpeta temporal, así que no tocan tu partida.

Para crear el ejecutable de Windows:

```bash
pip install -r requirements-build.txt
pyinstaller MiJuego.spec
```
