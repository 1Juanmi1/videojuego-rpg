from objetos import Objeto


COLECCIONABLES_POR_MUNDO = {
    1: (
        ("Semilla dorada", "berries.png", "Semilla brillante de la aldea.", 3),
        ("Semilla antigua", "berries.png", "Semilla encontrada junto al bosque.", 2),
        ("Flor azul", "berries.png", "Flor azul de pétalos delicados.", 2),
        ("Flor roja", "berries.png", "Flor roja que crece junto al camino.", 2),
        ("Flor amarilla", "berries.png", "Flor amarilla de la aldea.", 2),
        ("Piedra lisa", "rock.png", "Piedra pulida por el río.", 4),
        ("Piedra brillante", "rock.png", "Piedra que refleja la luz.", 4),
        ("Tronco pequeño", "wood.png", "Un tronco ligero y fácil de cargar.", 5),
        ("Tronco viejo", "wood.png", "Madera resistente para reparaciones.", 5),
        ("Hoja extraña", "tree.png", "Una hoja con una forma poco común.", 1),
    ),
    2: (
        ("Cristal del desierto", "cristald.png", "Cristal cálido hallado en la arena.", 1),
        ("Fragmento solar", "cristald.png", "Fragmento que conserva el calor del sol.", 1),
        ("Piedra caliente", "rock.png", "Piedra tibia del desierto.", 1),
        ("Arena dorada", "suelod.png", "Un puñado de arena brillante.", 1),
        ("Botella vacía", "berries.png", "Botella útil para cargar agua.", 1),
        ("Cantimplora", "berries.png", "Cantimplora con agua fresca.", 5),
        ("Escarabajo seco", "enemy1.png", "Caparazón de un escarabajo del desierto.", 1),
        ("Fragmento de ruina", "cristald.png", "Fragmento desprendido de una ruina.", 1),
        ("Moneda antigua", "rock.png", "Moneda desgastada por la arena.", 1),
        ("Hueso del desierto", "rock.png", "Hueso blanqueado por el sol.", 1),
    ),
    3: (
        ("Hongo verde", "berries.png", "Hongo que crece en la orilla del pantano.", 1),
        ("Hongo morado", "berries.png", "Hongo morado de aspecto extraño.", 1),
        ("Planta venenosa", "tree.png", "Planta del pantano; no es comestible.", 1),
        ("Raíz oscura", "wood.png", "Raíz húmeda de un árbol viejo.", 1),
        ("Piedra pantanosa", "rock.png", "Piedra cubierta de musgo.", 10),
        ("Baya venenosa", "berries.png", "Baya marcada; se guarda como objeto de misión.", 8),
        ("Frasco de lodo", "berries.png", "Lodo espeso dentro de un frasco.", 1),
        ("Alga extraña", "water.png", "Alga recogida en la niebla.", 1),
        ("Ojo de pantano", "cristald.png", "Piedra redonda que parece un ojo.", 1),
        ("Semilla mutante", "berries.png", "Semilla alterada por la humedad.", 1),
    ),
    4: (
        ("Cristal de hielo", "cristald.png", "Cristal de hielo azul.", 8),
        ("Bola de nieve", "berries.png", "Nieve compacta para construir.", 5),
        ("Hielo azul", "aguad.png", "Hielo de un tono azul intenso.", 1),
        ("Hielo antiguo", "aguad.png", "Fragmento de hielo muy antiguo.", 1),
        ("Rama congelada", "wood.png", "Rama resistente cubierta de escarcha.", 1),
        ("Piedra helada", "rock.png", "Piedra fría de la montaña.", 1),
        ("Copo brillante", "cristald.png", "Copo que no se derrite.", 1),
        ("Botón de muñeco", "rock.png", "Botón perdido en la nieve.", 1),
        ("Zanahoria congelada", "berries.png", "Una zanahoria completamente congelada.", 1),
        ("Fragmento glacial", "cristald.png", "Esquirla de un glaciar antiguo.", 1),
    ),
    5: (
        ("Peón blanco", "chess.png", "Pieza blanca de un tablero antiguo.", 1),
        ("Peón negro", "chess.png", "Pieza negra de un tablero antiguo.", 1),
        ("Torre blanca", "chess.png", "Torre blanca tallada en piedra.", 1),
        ("Torre negra", "chess.png", "Torre negra tallada en piedra.", 1),
        ("Caballo blanco", "chess.png", "Caballo blanco del tablero.", 1),
        ("Caballo negro", "chess.png", "Caballo negro del tablero.", 1),
        ("Alfil blanco", "chess.png", "Alfil blanco de cerámica.", 1),
        ("Alfil negro", "chess.png", "Alfil negro de cerámica.", 1),
        ("Reina blanca", "chess.png", "Reina blanca, pieza de colección.", 1),
        ("Reina negra", "chess.png", "Reina negra, pieza de colección.", 1),
    ),
    6: (
        ("Hoja antigua", "tree.png", "Hoja seca de un árbol milenario.", 5),
        ("Semilla del bosque", "berries.png", "Semilla del bosque profundo.", 1),
        ("Raíz gigante", "wood.png", "Raíz gruesa de un árbol antiguo.", 1),
        ("Corteza antigua", "wood.png", "Trozo de corteza muy resistente.", 1),
        ("Rama torcida", "wood.png", "Rama con una forma imposible.", 1),
        ("Baya azul", "berries.png", "Baya azul del bosque.", 5),
        ("Baya roja", "berries.png", "Baya roja del bosque.", 5),
        ("Hongo brillante", "cristald.png", "Hongo que emite un brillo tenue.", 1),
        ("Piedra ancestral", "rock.png", "Piedra tallada por generaciones.", 1),
        ("Flor nocturna", "berries.png", "Flor que abre sus pétalos de noche.", 1),
    ),
    7: (
        ("Fragmento de realidad", "cristald.png", "Un fragmento de realidad quebrada.", 1),
        ("Cubo extraño", "rock.png", "Un cubo que parece cambiar de forma.", 1),
        ("Piedra invertida", "rock.png", "Piedra que desafía la gravedad.", 1),
        ("Flor distorsionada", "berries.png", "Flor alterada por la distorsión.", 1),
        ("Semilla imposible", "berries.png", "Semilla que no debería existir.", 1),
        ("Cristal roto", "cristald.png", "Cristal fracturado en varios planos.", 1),
        ("Fragmento temporal", "cristald.png", "Un pequeño fragmento fuera del tiempo.", 1),
        ("Ojo extraño", "enemy2.png", "Objeto redondo que parece observarte.", 1),
        ("Objeto sin nombre", "wood.png", "Nadie sabe qué es este objeto.", 1),
        ("Pedazo de mapa", "caminod.png", "Un mapa incompleto del mundo distorsionado.", 1),
    ),
    8: (
        ("Sello antiguo", "cristald.png", "Sello de piedra del castillo final.", 2),
        ("Llave del castillo", "wood.png", "Llave que abre una puerta del castillo.", 1),
        ("Fragmento legendario", "cristald.png", "Fragmento con energía legendaria.", 1),
        ("Cristal final", "cristald.png", "Cristal del corazón del mundo.", 1),
        ("Medallón oscuro", "chess.png", "Medallón marcado con un símbolo oscuro.", 1),
        ("Corona rota", "castillod.png", "Corona dañada de un antiguo rey.", 1),
        ("Fragmento del jefe", "jefe finald.png", "Fragmento dejado por el guardián.", 1),
        ("Reliquia final", "cristald.png", "Reliquia de la última región.", 1),
        ("Cofre antiguo", "cofred.png", "Pequeño cofre de una época remota.", 1),
        ("Núcleo del mundo", "cristald.png", "Núcleo que mantiene unido el mundo.", 1),
    ),
}


# (id, nombre, objetivo, destino, cantidad, XP, descripción)
MISIONES_NUEVAS = (
    (1, "Semillas Perdidas", "recolectar", ("Semilla dorada", "Semilla antigua"), 5, 20, "Recolecta 5 semillas para la aldea."),
    (1, "La Piedra Sospechosa", "piedra", None, 5, 15, "Interactúa 5 veces con la piedra del bosque."),
    (1, "Flores para la Aldea", "recolectar", ("Flor azul", "Flor roja", "Flor amarilla"), 6, 25, "Recolecta 6 flores para la aldea."),
    (1, "El Mercader Hambriento", "recolectar", ("Bayas curativas", "Baya roja", "Baya azul"), 3, 30, "Encuentra 3 objetos de comida."),
    (1, "Problemas con las Piedras", "recolectar", ("Piedra lisa", "Piedra brillante"), 8, 30, "Recolecta 8 piedras."),
    (1, "La Gallina Desaparecida", "recolectar", "Gallina escondida", 1, 40, "Encuentra la gallina oculta en el bosque."),
    (1, "Madera para Reparaciones", "recolectar", ("Tronco pequeño", "Tronco viejo"), 10, 50, "Recolecta 10 troncos."),
    (1, "Primer Entrenamiento", "enemigo", "debil", 5, 50, "Derrota 5 enemigos débiles."),
    (1, "El Cofre Perdido", "cofre_oculto", None, 1, 60, "Encuentra un cofre oculto."),
    (1, "El Camino Bloqueado", "enemigo", None, 8, 70, "Derrota 8 enemigos del bosque."),
    (2, "Agua Escasa", "recolectar", "Cantimplora", 5, 25, "Encuentra 5 objetos relacionados con agua."),
    (2, "Arena en los Zapatos", "explorar", None, 3, 30, "Recorre tres zonas del desierto."),
    (2, "La Piedra Caliente", "recolectar", "Piedra caliente", 1, 30, "Encuentra una piedra especial del desierto."),
    (2, "Cazador de Escarabajos", "enemigo", None, 8, 50, "Derrota 8 enemigos del desierto."),
    (2, "El Cofre Enterrado", "cofre_oculto", None, 1, 55, "Encuentra un cofre escondido en la arena."),
    (2, "La Caravana", "hablar", "mercader", 1, 45, "Encuentra al mercader de la caravana."),
    (2, "Sombras en la Arena", "enemigo", None, 10, 60, "Derrota 10 enemigos en el desierto."),
    (2, "Madera Imposible", "recolectar", "Madera", 8, 55, "Recolecta 8 troncos en el desierto."),
    (2, "La Tormenta", "tormenta", None, 1, 65, "Sobrevive a una tormenta de arena."),
    (2, "Guardián del Desierto", "jefe", None, 1, 100, "Derrota al jefe del desierto."),
    (3, "Burbujas Extrañas", "burbujas", None, 10, 30, "Interactúa con 10 zonas de burbujas."),
    (3, "La Planta Perdida", "recolectar", "Planta venenosa", 1, 30, "Encuentra una planta especial."),
    (3, "Piedras del Pantano", "recolectar", "Piedra pantanosa", 10, 35, "Recolecta 10 piedras del pantano."),
    (3, "Cazador de Criaturas", "enemigo", None, 10, 60, "Derrota 10 criaturas del pantano."),
    (3, "El Camino Hundido", "camino_secreto", None, 1, 40, "Encuentra una ruta secreta."),
    (3, "El Cofre de la Niebla", "cofre_oculto", None, 1, 45, "Encuentra un cofre oculto entre la niebla."),
    (3, "Berries Extrañas", "recolectar", "Baya venenosa", 8, 35, "Recolecta 8 berries extrañas."),
    (3, "El Mercader del Pantano", "comercio", "mercader", 1, 50, "Completa un intercambio con el mercader."),
    (3, "La Zona Prohibida", "explorar", None, 3, 45, "Explora una zona escondida del pantano."),
    (3, "Señor del Pantano", "jefe", None, 1, 100, "Derrota al jefe del pantano."),
    (4, "Construyendo un Muñeco", "recolectar", "Bola de nieve", 5, 30, "Recolecta materiales para construir un muñeco de nieve."),
    (4, "El Muñeco Perdido", "cofre_oculto", None, 1, 35, "Encuentra el muñeco de nieve escondido."),
    (4, "Huellas en la Nieve", "recolectar", "Rama congelada", 1, 35, "Sigue las huellas y encuentra la rama congelada."),
    (4, "Frío Peligroso", "enemigo", None, 10, 60, "Derrota 10 enemigos."),
    (4, "Madera Congelada", "recolectar", "Madera", 10, 45, "Recolecta 10 troncos congelados."),
    (4, "Cristales de Hielo", "recolectar", "Cristal de hielo", 8, 45, "Recolecta 8 cristales de hielo."),
    (4, "La Cueva Helada", "camino_secreto", None, 1, 45, "Encuentra la entrada secreta a la cueva helada."),
    (4, "El Cofre Congelado", "cofre_oculto", None, 1, 50, "Encuentra un cofre especial congelado."),
    (4, "La Tormenta de Nieve", "nieve", None, 1, 55, "Sobrevive a una tormenta de nieve."),
    (4, "Guardián Glacial", "jefe", None, 1, 100, "Derrota al guardián glacial."),
    (5, "El Peón Perdido", "recolectar", "Peón blanco", 1, 30, "Encuentra una pieza del tablero."),
    (5, "Movimiento Sospechoso", "pieza", None, 1, 35, "Sigue una pieza que cambia de posición."),
    (5, "Jaque", "enemigo", None, 10, 60, "Derrota 10 enemigos."),
    (5, "Torre Perdida", "recolectar", "Torre blanca", 1, 35, "Encuentra la torre escondida."),
    (5, "Caballo Rebelde", "recolectar", "Caballo negro", 1, 40, "Encuentra el caballo especial."),
    (5, "La Reina", "mision", None, 1, 45, "Completa una misión entregada por un habitante."),
    (5, "Tablero Secreto", "camino_secreto", None, 1, 45, "Encuentra una zona oculta del tablero."),
    (5, "Cofre del Rey", "cofre_oculto", None, 1, 50, "Encuentra el cofre del rey."),
    (5, "Jaque Mate", "enemigo", None, 15, 75, "Derrota 15 enemigos."),
    (5, "Rey del Tablero", "jefe", None, 1, 100, "Derrota al rey del tablero."),
    (6, "Árboles Perdidos", "recolectar", "Hoja antigua", 5, 35, "Encuentra 5 árboles especiales siguiendo sus hojas."),
    (6, "Madera Antigua", "recolectar", "Madera", 15, 50, "Recolecta 15 troncos antiguos."),
    (6, "La Cueva", "camino_secreto", None, 1, 40, "Encuentra una cueva escondida."),
    (6, "La Planta Misteriosa", "recolectar", "Semilla del bosque", 1, 40, "Encuentra una planta rara."),
    (6, "Cazador del Bosque", "enemigo", None, 15, 75, "Derrota 15 enemigos del bosque."),
    (6, "Berries Antiguas", "recolectar", ("Baya azul", "Baya roja"), 10, 45, "Recolecta 10 berries antiguas."),
    (6, "El Guardián del Árbol", "hablar", "npc_oculto", 1, 50, "Encuentra y habla con el NPC escondido."),
    (6, "Camino Perdido", "camino_secreto", None, 1, 45, "Encuentra una ruta secreta."),
    (6, "El Cofre Verde", "cofre_oculto", None, 1, 55, "Encuentra el cofre secreto del bosque."),
    (6, "Señor del Bosque", "jefe", None, 1, 100, "Derrota al jefe del bosque."),
    (7, "La Realidad Rota", "anomalia", None, 5, 45, "Encuentra e interactúa con 5 anomalías."),
    (7, "Objetos Imposibles", "recolectar", "coleccionables", 8, 50, "Recolecta 8 objetos distorsionados."),
    (7, "El Camino que No Existe", "camino_secreto", None, 1, 50, "Encuentra una zona secreta."),
    (7, "Enemigos Distorsionados", "enemigo", None, 15, 80, "Derrota 15 enemigos distorsionados."),
    (7, "El Objeto Perdido", "recolectar", "Objeto sin nombre", 1, 45, "Encuentra un objeto oculto."),
    (7, "El Cofre Invertido", "cofre_oculto", None, 1, 55, "Encuentra el cofre invertido."),
    (7, "La Zona Cambiante", "explorar", None, 3, 50, "Explora tres áreas diferentes."),
    (7, "Error del Mundo", "objeto_distorsionado", None, 5, 60, "Interactúa con 5 objetos distorsionados."),
    (7, "Última Anomalía", "anomalia", None, 1, 65, "Encuentra la anomalía final."),
    (7, "Señor de la Distorsión", "jefe", None, 1, 125, "Derrota al señor de la distorsión."),
    (8, "La Puerta Final", "castillo", None, 1, 50, "Encuentra e inspecciona la entrada del castillo."),
    (8, "Guardianes", "enemigo", None, 10, 75, "Derrota 10 enemigos de alto nivel."),
    (8, "El Primer Sello", "recolectar", "Sello antiguo", 1, 55, "Encuentra el primer sello."),
    (8, "El Segundo Sello", "recolectar", "Sello antiguo", 2, 60, "Encuentra el segundo sello."),
    (8, "La Llave", "recolectar", "Llave del castillo", 1, 65, "Encuentra la llave del castillo."),
    (8, "Las Murallas", "enemigo", None, 15, 85, "Derrota a todos los enemigos exteriores."),
    (8, "El Salón", "salon", None, 1, 70, "Explora el salón del castillo."),
    (8, "El Último Cofre", "cofre_oculto", None, 1, 75, "Encuentra el cofre secreto final."),
    (8, "Antes del Final", "guardianes", None, 15, 100, "Derrota a todos los guardianes."),
    (8, "El Jefe Final", "jefe", None, 1, 500, "Derrota al jefe final y reclama su recompensa."),
)


ARMAS_NUEVAS = (
    ("Espada oxidada", 2, 1.2, "Espada sencilla encontrada en una ruina.", "wood.png"),
    ("Espada de bosque", 4, 1.8, "Hoja ligera hecha con madera antigua.", "tree.png"),
    ("Espada glacial", 6, 1.6, "Espada fría con un filo de cristal.", "cristald.png"),
    ("Espada solar", 7, 2.0, "Espada que brilla bajo la luz.", "cristald.png"),
    ("Martillo pesado", 9, 0.8, "Arma lenta de gran impacto.", "rock.png"),
    ("Bastón extraño", 5, 2.1, "Bastón de origen desconocido.", "wood.png"),
    ("Lanza antigua", 8, 1.4, "Lanza recuperada de una cámara antigua.", "enemigod.png"),
    ("Arma distorsionada", 11, 1.3, "Arma alterada por la distorsión.", "enemigod2.png"),
)

ARMADURAS_NUEVAS = (
    ("Armadura de cuero", 8, "Armadura ligera de cuero."),
    ("Armadura de hierro", 14, "Armadura resistente de hierro."),
    ("Armadura del bosque", 18, "Armadura reforzada con corteza."),
    ("Armadura del desierto", 20, "Armadura preparada para el calor."),
    ("Armadura pantanosa", 22, "Armadura impermeable del pantano."),
    ("Armadura glacial", 26, "Armadura cubierta de placas de hielo."),
    ("Armadura de ajedrez", 28, "Armadura decorada con piezas del tablero."),
    ("Armadura distorsionada", 35, "Armadura resistente al mundo distorsionado."),
    ("Armadura legendaria", 42, "Armadura legendaria del castillo."),
)

DEFINICIONES_EQUIPO = (
    {
        "nombre": "Armadura Solar", "tipo": "armadura", "defense": 48,
        "rareza": "Épica",
        "descripcion": "Placas doradas que resisten los golpes más duros.",
    },
    {
        "nombre": "Armadura de Dragón", "tipo": "armadura", "defense": 62,
        "rareza": "Legendaria",
        "descripcion": "Escamas antiguas endurecidas por el fuego.",
    },
    {
        "nombre": "Armadura Celestial", "tipo": "armadura", "defense": 72,
        "rareza": "Mítica",
        "descripcion": "Una coraza luminosa forjada para el héroe del reino.",
    },
    {
        "nombre": "Botas del Viento", "tipo": "botas",
        "bono_velocidad": 0.10, "rareza": "Rara",
        "descripcion": "Aumentan la velocidad de movimiento un 10%.",
    },
    {
        "nombre": "Botas Sombrías", "tipo": "botas",
        "bono_velocidad": 0.15, "rareza": "Épica",
        "descripcion": "Aumentan la velocidad de movimiento un 15%.",
    },
    {
        "nombre": "Botas del Trueno", "tipo": "botas",
        "bono_velocidad": 0.20, "rareza": "Legendaria",
        "descripcion": "Aumentan la velocidad de movimiento un 20%.",
    },
    {
        "nombre": "Escudo Real", "tipo": "escudo", "defense": 12,
        "rareza": "Rara",
        "descripcion": "Añade 12 puntos de defensa mientras está equipado.",
    },
    {
        "nombre": "Escudo de Cristal", "tipo": "escudo", "defense": 20,
        "rareza": "Épica",
        "descripcion": "Añade 20 puntos de defensa mientras está equipado.",
    },
    {
        "nombre": "Escudo Supremo", "tipo": "escudo", "defense": 30,
        "probabilidad_reflejo": 0.15, "rareza": "Mítica",
        "descripcion": "Añade 30 de defensa y refleja la mitad del daño recibido con 15% de probabilidad.",
    },
    {
        "nombre": "Corona Solar", "tipo": "reliquia", "bono_vida": 25,
        "rareza": "Mítica",
        "descripcion": "Aumenta la vida máxima en 25 puntos.",
    },
    {
        "nombre": "Máscara Antigua", "tipo": "reliquia",
        "bono_dialogo": 0.25, "rareza": "Épica",
        "descripcion": "Aumenta la posibilidad de descubrir una pista secreta al hablar.",
    },
    {
        "nombre": "Amuleto del Dragón", "tipo": "reliquia",
        "bono_danio": 0.20, "rareza": "Mítica",
        "descripcion": "Aumenta el daño de tus armas en un 20%.",
    },
    {
        "nombre": "Capa Fantasmal", "tipo": "reliquia",
        "bono_velocidad": 0.15, "rareza": "Mítica",
        "descripcion": "Aumenta la velocidad de movimiento en un 15%.",
    },
    {
        "nombre": "Corazón de Fénix", "tipo": "reliquia",
        "revivir_combate": True, "rareza": "Mítica",
        "descripcion": "Una vez por combate, evita un golpe letal y te deja con 1 HP.",
    },
    {
        "nombre": "Prisma Celestial", "tipo": "reliquia",
        "bono_energia": 20, "rareza": "Mítica",
        "descripcion": "Aumenta la energía máxima en 20 puntos.",
    },
    {
        "nombre": "Sello de los Ancestros", "tipo": "reliquia",
        "bono_experiencia": 0.20, "rareza": "Mítica",
        "descripcion": "Aumenta en 20% la experiencia obtenida.",
    },
    {
        "nombre": "Fragmento del Vacío", "tipo": "reliquia",
        "bono_defensa": 0.10, "rareza": "Mítica",
        "descripcion": "Reduce en 10% adicional el daño recibido.",
    },
)

RECOMPENSAS_JEFES_EQUIPO = {
    3: "Armadura de Dragón",
    5: "Botas del Trueno",
    7: "Escudo Supremo",
    8: "Corona Solar",
}

RECOMPENSAS_MISIONES_EQUIPO = {
    "expansion_M010": (
        "Amuleto del Dragón", "Sello de los Ancestros",
    ),
    "expansion_M020": (
        "Capa Fantasmal", "Botas Sombrías", "Escudo de Cristal",
    ),
    "expansion_M040": (
        "Corazón de Fénix", "Fragmento del Vacío", "Armadura Celestial",
    ),
    "expansion_M060": (
        "Prisma Celestial", "Armadura Solar", "Botas del Viento",
        "Escudo Real",
    ),
}


def crear_equipo_nuevo():
    return [
        Objeto(
            -1, -1, **{
                **definicion,
                "archivo_sprite": None,
                "quantity": 1,
            },
        )
        for definicion in DEFINICIONES_EQUIPO
    ]


def crear_equipo(nombre):
    definicion = next(
        (
            entrada for entrada in DEFINICIONES_EQUIPO
            if entrada["nombre"] == nombre
        ),
        None,
    )
    if definicion is None:
        raise ValueError(f"No existe el equipo '{nombre}'.")
    return Objeto(
        -1, -1, **{
            **definicion,
            "archivo_sprite": None,
            "quantity": 1,
        },
    )


def crear_objetos_coleccion(mundo_id):
    return [
        Objeto(
            -1, -1, nombre, "recurso", archivo_sprite=sprite,
            quantity=cantidad, descripcion=descripcion,
        )
        for nombre, sprite, descripcion, cantidad
        in COLECCIONABLES_POR_MUNDO[mundo_id]
    ]


def crear_armas_nuevas():
    return [
        Objeto(
            -1, -1, nombre, "arma", archivo_sprite=sprite,
            damage=daño, attacks_per_second=velocidad, quantity=1,
            descripcion=descripcion,
        )
        for nombre, daño, velocidad, descripcion, sprite in ARMAS_NUEVAS
    ]


def crear_armaduras_nuevas():
    return [
        Objeto(
            -1, -1, nombre, "armadura", archivo_sprite="cristald.png",
            defense=defensa, quantity=1, descripcion=descripcion,
        )
        for nombre, defensa, descripcion in ARMADURAS_NUEVAS
    ]
