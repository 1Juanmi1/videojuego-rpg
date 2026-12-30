import pygame
from escenariojuego import EscenarioJuego
from ajustesjuego import ANCHO, ALTO, FPS

def main():
    pygame.init()
    ventana = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Videojuego RPG Optimizado")

    juego = EscenarioJuego(ventana)
    reloj = pygame.time.Clock()

    corriendo = True
    while corriendo:
        delta_ms = reloj.tick(FPS)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            juego.procesar_evento(evento)

        juego.actualizar(delta_ms)
        juego.dibujar()
        corriendo = corriendo and not juego.salir

    juego.cerrar()
    pygame.quit()

if __name__ == "__main__":
    main()
