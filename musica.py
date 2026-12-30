from pathlib import Path
import logging

import pygame

from rutas import ruta_recurso


class MusicManager:
    def __init__(self, music_directory=None):
        self.music_directory = (
            ruta_recurso("proyectoRPG", "musica")
            if music_directory is None else Path(music_directory)
        )
        self.current_track = None
        self.last_error = None
        self.enabled = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error as error:
            self.enabled = False
            self.last_error = str(error)
            logging.warning("No se pudo iniciar el audio del juego: %s", error)

    def play(self, filename, loops=-1):
        if not self.enabled:
            return False
        track = (self.music_directory / filename).resolve()
        if self.current_track == track and pygame.mixer.music.get_busy():
            return True
        try:
            pygame.mixer.music.load(str(track))
            pygame.mixer.music.play(loops)
        except (pygame.error, OSError) as error:
            self.current_track = None
            self.last_error = str(error)
            logging.warning("No se pudo reproducir la música %s: %s", track, error)
            return False
        self.current_track = track
        self.last_error = None
        return True

    def stop(self):
        if self.enabled and pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self.current_track = None

    def close(self):
        self.stop()
