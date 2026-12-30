ARMADURAS_DISPONIBLES = (
    ("Túnica remendada", 5),
    ("Chaleco de cuero", 10),
    ("Armadura de cobre", 15),
    ("Cota de hierro", 20),
    ("Manto de montaña", 25),
    ("Coraza tropical", 30),
    ("Armadura de ruinas", 35),
    ("Armadura distorsionada", 40),
    ("Armadura del castillo", 45),
)


class Inventario:
    def __init__(self):
        self.objetos = []
        self.armas = []
        self.armaduras = []
        self.botas = []
        self.escudos = []
        self.reliquias = []
        self.objetos_curativos = []
        self.misiones = []
        self.comicos = []
        self.bombas = []
        self.recursos = []
        self.objetos_generales = []

    def agregar(self, objeto):
        if objeto in self.objetos:
            return False

        existente = next(
            (
                item for item in self.objetos
                if item.nombre == objeto.nombre
                and item.tipo == objeto.tipo
                and item.damage == objeto.damage
                and item.healing == objeto.healing
                and item.attacks_per_second == objeto.attacks_per_second
                and item.defense == objeto.defense
                and item.descripcion == objeto.descripcion
                and item.rareza == objeto.rareza
                and item.bono_velocidad == objeto.bono_velocidad
                and item.bono_vida == objeto.bono_vida
                and item.bono_danio == objeto.bono_danio
                and item.bono_experiencia == objeto.bono_experiencia
                and item.bono_defensa == objeto.bono_defensa
                and item.probabilidad_reflejo == objeto.probabilidad_reflejo
                and item.bono_energia == objeto.bono_energia
                and item.revivir_combate == objeto.revivir_combate
                and item.bono_dialogo == objeto.bono_dialogo
            ),
            None,
        )
        if existente is not None:
            existente.quantity += objeto.quantity
            return True

        self.objetos.append(objeto)
        categorias = {
            "arma": self.armas,
            "special": self.armas,
            "armadura": self.armaduras,
            "botas": self.botas,
            "escudo": self.escudos,
            "reliquia": self.reliquias,
            "curativo": self.objetos_curativos,
            "mision": self.misiones,
            "cómico": self.comicos,
            "comico": self.comicos,
            "bomba": self.bombas,
            "recurso": self.recursos,
        }
        categoria = categorias.get(getattr(objeto, "tipo", ""))
        if categoria is not None:
            categoria.append(objeto)
        else:
            self.objetos_generales.append(objeto)
        return True

    def remover(self, objeto):
        if objeto not in self.objetos:
            return False

        self.objetos.remove(objeto)
        for categoria in (
            self.armas, self.armaduras, self.objetos_curativos, self.misiones,
            self.botas, self.escudos, self.reliquias, self.comicos,
            self.bombas, self.recursos, self.objetos_generales,
        ):
            if objeto in categoria:
                categoria.remove(objeto)
        return True

    def listar(self):
        return [obj.nombre for obj in self.objetos]

    def obtener_por_tipo(self, *tipos):
        return [
            objeto for objeto in self.objetos
            if objeto.tipo in tipos and objeto.quantity > 0
        ]

    def reconstruir_categorias(self):
        categorias = Inventario()
        for objeto in self.objetos:
            categorias.agregar(objeto)
        self.__dict__.update(categorias.__dict__)

    @property
    def dinero(self):
        return getattr(self, "_dinero", 0)

    @dinero.setter
    def dinero(self, cantidad):
        self._dinero = max(0, int(cantidad))
