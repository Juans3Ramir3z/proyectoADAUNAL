"""Lo que devuelve un algoritmo de búsqueda: solución y contadores."""

from dataclasses import dataclass, field

OPTIMO_CERTIFICADO = "ÓPTIMO CERTIFICADO"   # se descartó o evaluó todo
NO_CERTIFICADO = "NO CERTIFICADO"           # hay solución, pero quedó algo sin explorar
SIN_SOLUCION = "SIN SOLUCIÓN"               # ninguna configuración quedó evaluada completa


@dataclass
class Resultado:
    algoritmo: str
    configuracion: tuple = None     # mejor configuración COMPLETAMENTE evaluada
    aciertos: int = None            # sus aciertos (de n)
    estado: str = SIN_SOLUCION

    # Evaluador
    consultas_nuevas: int = 0       # las que gastan presupuesto
    consultas_reutilizadas: int = 0  # respondidas desde la caché
    presupuesto_restante: int = 0

    # Configuraciones
    configuraciones_completas: int = 0  # evaluadas en las n instancias

    # Árbol (solo Backtracking). visitados = expandidos + podadas + hojas
    nodos_visitados: int = 0        # llamadas a la función recursiva
    nodos_expandidos: int = 0       # nodos internos cuyos hijos se recorrieron
    ramas_podadas: int = 0          # nodos internos cortados por la cota
    hojas_visitadas: int = 0        # configuraciones completas alcanzadas
    hojas_cortadas: int = 0         # hojas abandonadas: ya no podían mejorar
    configuraciones_podadas: int = 0  # hojas dentro de ramas podadas (nunca visitadas)

    # Cotas (no son consultas, pero cuestan tiempo)
    cotas_calculadas: int = 0
    comprobaciones_cota: int = 0    # preguntas "¿cabe la instancia t?"

    # Tiempos en segundos
    tiempo_preprocesamiento: float = 0.0
    tiempo_busqueda: float = 0.0

    # Heurísticos
    muestra: int = None             # instancias sobre las que se midió `aciertos`
                                    # (None en los exactos: siempre son las n)
    motivo_fin: str = ""            # por qué se detuvo
    rondas: int = 0                 # Successive Halving
    pasadas: int = 0                # Coordinate Search
    historial: list = field(default_factory=list)  # rondas o trayectoria

    def registrar_mejora(self, configuracion, aciertos):
        """Guarda la configuración solo si mejora ESTRICTAMENTE.

        Con empate se conserva la que se encontró primero.
        """
        if self.aciertos is None or aciertos > self.aciertos:
            self.configuracion = configuracion
            self.aciertos = aciertos

    def cerrar(self, evaluador, termino):
        """Fija el estado final. `termino` es False si se agotó el presupuesto."""
        self.presupuesto_restante = evaluador.restante
        if self.configuracion is None:
            self.estado = SIN_SOLUCION
        elif termino:
            self.estado = OPTIMO_CERTIFICADO
        else:
            self.estado = NO_CERTIFICADO
