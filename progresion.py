import sonidos


class SistemaNiveles:
    REQUISITOS_EXP = (100, 150, 225, 325)

    def __init__(self, nivel_maximo=None):
        self.nivel_maximo = nivel_maximo

    def requisito_para(self, nivel):
        if nivel <= len(self.REQUISITOS_EXP):
            return self.REQUISITOS_EXP[nivel - 1]
        requisito = self.REQUISITOS_EXP[-1]
        for _ in range(len(self.REQUISITOS_EXP), nivel):
            requisito = (requisito * 3 + 1) // 2
        return requisito

    def agregar_experiencia(self, jugador, cantidad, mensajes=None):
        reliquia = jugador._reliquia()
        multiplicador = 1 + (
            reliquia.bono_experiencia if reliquia else 0
        )
        cantidad = max(0, int(cantidad * multiplicador))
        if cantidad == 0:
            return 0
        jugador.experiencia += cantidad
        jugador.experiencia_total += cantidad
        if mensajes:
            mensajes.agregar(f"+{cantidad} EXP")

        while (
            jugador.experiencia >= jugador.experiencia_necesaria
            and (
                self.nivel_maximo is None
                or jugador.nivel < self.nivel_maximo
            )
        ):
            jugador.experiencia -= jugador.experiencia_necesaria
            jugador.nivel += 1
            jugador.vida = min(
                jugador.vida_maxima, jugador.vida + jugador.VIDA_POR_NIVEL,
            )
            sonidos.reproducir("nivel")
            jugador.experiencia_necesaria = self.requisito_para(jugador.nivel)
            if mensajes:
                mensajes.agregar(f"¡Subiste al nivel {jugador.nivel}!")
        if (
            self.nivel_maximo is not None
            and jugador.nivel >= self.nivel_maximo
        ):
            jugador.experiencia = 0
        return cantidad
