from dataclasses import dataclass


@dataclass(frozen=True)
class MundoConfig:
    nombre: str
    color_cesped: tuple[int, int, int]
    densidad_arboles: float
    cantidad_agua: int
    densidad_paredes: float
    npc: tuple[tuple[str, str, str], ...]


NPCS_NUEVOS = {
    3: (
        ("Lía", "femenino", "La marea deja pistas si sabes mirar."),
        ("Tomás", "masculino", "Vi huellas junto a las palmeras."),
        ("Marina", "femenino", "Algunos cofres llegan flotando."),
        ("Bruno", "masculino", "El sendero del este es más seguro."),
        ("Coral", "femenino", "La isla guarda una historia antigua."),
        ("Nico", "masculino", "Si oyes burbujas, revisa la costa."),
        ("Sol", "femenino", "No todo brillo bajo el agua es tesoro."),
        ("Paco", "masculino", "Mi mapa tiene una mancha de jugo."),
    ),
    4: (
        ("Alba", "femenino", "La montaña premia a quien va despacio."),
        ("Damián", "masculino", "El paso alto está lleno de piedras sueltas."),
        ("Vera", "femenino", "Un eco me respondió con mi propia voz."),
        ("Gael", "masculino", "Vi luz cerca de una pared antigua."),
        ("Iris", "femenino", "Las rutas seguras no siempre son rectas."),
        ("Rafa", "masculino", "El viento aquí sabe silbar."),
        ("Nora", "femenino", "Busca marcas en las rocas."),
        ("Teo", "masculino", "Mi cabra conoce todos los atajos."),
    ),
    5: (
        ("Mila", "femenino", "Las praderas esconden caminos tranquilos."),
        ("Leo", "masculino", "Un cofre apareció cerca del arroyo."),
        ("Amapola", "femenino", "Las flores crecen donde nadie pisa."),
        ("Ciro", "masculino", "El viejo granero cruje aunque no hay viento."),
        ("Elsa", "femenino", "Escuché una historia junto al camino."),
        ("Pablo", "masculino", "Mi espantapájaros es muy buen guardia."),
        ("Rita", "femenino", "Una piedra parece señalar al norte."),
        ("Beto", "masculino", "Hoy el trigo tiene cara de lunes."),
    ),
    6: (
        ("Ada", "femenino", "Las ruinas recuerdan cada paso."),
        ("César", "masculino", "No toques las paredes que brillan."),
        ("Mara", "femenino", "Encontré letras bajo el polvo."),
        ("Iván", "masculino", "Un cofre antiguo sigue cerrado."),
        ("Noemí", "femenino", "El pasillo norte no aparece en mi mapa."),
        ("Ulises", "masculino", "Las piedras hacen eco de noche."),
        ("Dora", "femenino", "Alguien dejó un libro junto al muro."),
        ("Félix", "masculino", "Estoy casi seguro de que esa estatua parpadeó."),
    ),
}

CONFIGS = {
    3: MundoConfig("Isla tropical", (92, 132, 94), 0.22, 7, 0.0, NPCS_NUEVOS[3]),
    4: MundoConfig("Montañas", (132, 132, 132), 0.12, 2, 0.13, NPCS_NUEVOS[4]),
    5: MundoConfig("Praderas", (118, 145, 87), 0.16, 2, 0.0, NPCS_NUEVOS[5]),
    6: MundoConfig("Ruinas antiguas", (118, 110, 94), 0.08, 1, 0.18, NPCS_NUEVOS[6]),
    7: MundoConfig("Mundo Distorsionado", (76, 64, 94), 0.04, 2, 0.12, ()),
    8: MundoConfig("Mundo del Ajedrez", (74, 64, 82), 0.02, 0, 0.04, ()),
}

_MISIONES = (
    ("explorar", "Sigue las marcas antiguas hasta un rincón sin explorar.", "Rastros del sendero", 1),
    ("cofre", "Recupera el cofre que alguien dejó junto al camino.", "Tesoro extraviado", 1),
    ("enemigo", "Ahuyenta a las criaturas que rondan el asentamiento.", "Zona segura", 2),
    ("hablar", "Consulta a dos habitantes sobre los cambios de la región.", "Rumores locales", 2),
    ("cofre", "Reúne provisiones de los cofres de esta zona.", "Reserva de provisiones", 2),
    ("objeto", "Entrega una madera resistente para reparar una vivienda.", "Reparación urgente", 1),
    ("explorar", "Busca una ruta alternativa entre los puntos más alejados.", "Camino alternativo", 2),
    ("enemigo", "Derrota a varias criaturas para proteger a los viajeros.", "Patrulla peligrosa", 3),
    ("secreto", "Investiga la señal extraña que apareció cerca del poblado.", "Señal misteriosa", 1),
    ("cofre", "Abre el cofre que contiene herramientas para la comunidad.", "Herramientas perdidas", 1),
    ("hablar", "Pregunta a dos personas distintas por una historia local.", "Voces del lugar", 2),
    ("enemigo", "Limpia la zona de criaturas que bloquean el paso.", "Paso despejado", 2),
    ("explorar", "Recorre tres sectores nuevos y dibuja sus caminos.", "Mapa de campo", 3),
    ("objeto", "Encuentra madera y llévala a quien la necesita.", "Material de construcción", 1),
    ("cofre", "Busca y abre varios cofres para reunir suministros.", "Búsqueda de suministros", 3),
    ("secreto", "Sigue las pistas hasta descubrir un secreto de la región.", "Verdad escondida", 1),
    ("hablar", "Compara los testimonios de dos habitantes de la zona.", "Testigos del camino", 2),
    ("enemigo", "Derrota a las criaturas que amenazan el sendero principal.", "Defensa del sendero", 3),
    ("explorar", "Explora los alrededores y localiza tres lugares distintos.", "Límites conocidos", 3),
    ("secreto", "Comprueba qué se oculta tras el último indicio.", "Último indicio", 1),
)


def crear_misiones(mundo_id):
    configuracion = CONFIGS[mundo_id]
    nombres = configuracion.npc
    misiones = []
    for indice in range(20):
        tipo, accion, objetivo, cantidad = _MISIONES[indice]
        nombre_npc = nombres[indice % len(nombres)][0]
        numero = indice + 1
        descripcion = f"{accion} en {configuracion.nombre.lower()}."
        misiones.append({
            "id": f"mundo_{mundo_id}_mision_{numero:02d}",
            "nombre": f"{objetivo}: {nombre_npc} {numero}",
            "descripcion": descripcion,
            "objetivo_tipo": tipo,
            "objetivo_enemigo": None,
            "objeto_requerido": "Madera" if tipo == "objeto" else None,
            "required_progress": cantidad,
            "recompensa_experiencia": 20 + 5 * (numero % 5),
            "npc_indice": indice % len(nombres),
        })
    return misiones
