"""Un robot recorre los mundos 1 a 6 y comprueba que todo se puede completar."""
from batallas import Batalla
from conftest import viajar


def misiones(mapa):
    return list({
        m.id: m for m in [*mapa.misiones, *(m for n in mapa.npcs for m in n.misiones)]
    }.values())


def hablar_con_todos(juego):
    for _ in range(12):
        for npc in juego.mapa.npcs:
            oculto, npc.oculto = npc.oculto, False
            juego.jugador.x, juego.jugador.y = npc.x, npc.y
            juego.jugador.interactuar(
                [npc], [], juego.mensajes, juego.sistema_misiones,
                on_npc_interaction=juego._registrar_interaccion_narrativa,
            )
            npc.oculto = oculto


def test_se_puede_llegar_al_100_por_ciento(juego):
    for mundo in range(1, 7):
        if mundo != 1:
            viajar(juego, mundo)
        mapa, sistema = juego.mapa, juego.sistema_misiones
        for mision in misiones(mapa):
            sistema.aceptar(mision)
        hablar_con_todos(juego)
        for cofre in mapa.cofres:
            oculto, cofre.oculto = cofre.oculto, False
            cofre.interactuar(juego.jugador, juego.mensajes)
            cofre.oculto = oculto and getattr(cofre, "en_casa", False)
        for enemigo in mapa.enemigos:
            batalla = Batalla(juego.jugador, enemigo, juego.mensajes, sistema)
            enemigo.recibir_daño(10 ** 6)
            batalla._resolver_derrota_enemigo()
        for x in range(0, mapa.ancho * 40, 400):
            for y in range(0, mapa.alto * 40, 400):
                juego.jugador.x, juego.jugador.y = x, y
                juego._actualizar_exploracion()
        for marcador in mapa.elementos_mision:
            marcador.oculto = False
            juego.jugador.x, juego.jugador.y = marcador.x, marcador.y
            juego._interactuar_marcador_mision()
        roca = mapa.elemento_secreto
        for i in range(31 if mundo == 1 else 6):
            juego.jugador.x, juego.jugador.y = roca.x, roca.y + 10
            if mundo == 1:
                sistema.registrar_evento("piedra", 1, evento_id=(1, i))
                sistema.registrar_evento("secreto", 1, evento_id=(1, i))
            else:
                juego.mensajes.limpiar()
                juego._interactuar()
        hablar_con_todos(juego)
        pendientes = [m.nombre for m in misiones(mapa) if not m.completada]
        assert not pendientes, f"Mundo {mundo}: {pendientes}"

    juego._actualizar_porcentaje()
    assert juego.progreso_porcentaje == 100
    assert juego.official_world7_unlocked
