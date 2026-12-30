import pygame

from conftest import pulsar, viajar
from escenariojuego import EscenarioJuego


def mision(juego, nombre):
    return next(
        m for m in juego.sistema_misiones.misiones.values() if m.nombre == nombre
    )


def test_partida_nueva_no_borra_la_anterior(juego, ventana, datos_temporales):
    juego.jugador.nivel = 30
    juego.guardar_partida()
    otro = EscenarioJuego(ventana)
    pulsar(otro, pygame.K_RETURN)
    assert otro.pantalla_nombre, "debe pedir confirmación"
    pulsar(otro, pygame.K_RETURN)
    assert list(datos_temporales.glob("*respaldo*.json"))


def test_cargar_conserva_el_historial(juego, ventana):
    viajar(juego, 2)
    otro = EscenarioJuego(ventana)
    assert otro.cargar_partida()
    tormenta = mision(otro, "La Tormenta")
    otro.sistema_misiones.aceptar(tormenta)
    assert tormenta.completada


def test_repara_partidas_antiguas_sin_historial(juego, ventana):
    viajar(juego, 2)
    tormenta = mision(juego, "La Tormenta")
    tormenta.activa = True
    datos = juego.gestor_guardado._serializar(juego)
    del datos["historial_eventos"]
    datos = juego.gestor_guardado._validar_datos(datos)
    otro = EscenarioJuego(ventana)
    otro.gestor_guardado._restaurar(otro, datos)
    assert mision(otro, "La Tormenta").completada


def test_cargar_desde_modo_prueba_no_congela_misiones(juego):
    juego.guardar_partida()
    juego._crear_portal_prueba()
    juego.rock_test_access_unlocked = True
    juego.mundos.transicionar(juego.jugador, 7, juego._test_portal, modo_prueba=True)
    juego._al_cambiar_mundo(7, modo_prueba=True)
    assert juego.cargar_partida()
    assert not juego.sistema_misiones.progreso_suspendido
    assert juego._perfil_normal_prueba is None


def test_habitantes_de_casas_no_aparecen_fuera(juego):
    casa = next(e for e in juego.mapa.entidades_casa.values() if e["npc"])
    npc = casa["npc"]
    juego.jugador.x, juego.jugador.y = npc.x, npc.y + 40
    for ahora in range(0, 300_000, 3000):
        juego.objetos_ocultos.actualizar(
            juego.jugador, [npc], juego.mensajes, None, ahora,
        )
    assert npc.oculto


def test_se_puede_seguir_jugando_despues_de_cargar(juego):
    juego.jugador.x, juego.jugador.y = 1200, 1200
    juego.guardar_partida()
    for mundo_guardado in (False, True):
        if mundo_guardado:
            viajar(juego, 2)
            viajar(juego, 1)
        assert juego.cargar_partida()
        for _ in range(3):
            juego.actualizar(16)
            juego.dibujar()
