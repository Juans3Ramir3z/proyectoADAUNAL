"""Evaluador sintético y control del presupuesto de consultas.

Una CONSULTA = probar una configuración sobre una instancia. Resultado 0 o 1.

Los algoritmos de búsqueda deben usar `Evaluador.evaluar`, que cobra cada
consulta nueva y nunca permite pasar de B.
"""

from collections import Counter

from src.configuraciones import validar


def cobertura(caso, config):
    """Unión de las reglas cubiertas por las instrucciones elegidas. Costo O(d)."""
    union = 0
    for categoria, opcion in enumerate(config):
        union |= caso.cobertura[categoria][opcion]  # OR de bits = unión
    return union


def evaluar(caso, config, t):
    """Y(c, i_t): 1 si TODAS las reglas exigidas están cubiertas. Costo O(d)."""
    faltantes = caso.instancias[t] & ~cobertura(caso, config)  # exigidas - cubiertas
    return 1 if faltantes == 0 else 0


class PresupuestoAgotado(Exception):
    """Se pidió una consulta nueva y ya no queda presupuesto."""


class Evaluador:
    """Evaluador con presupuesto B y memoria (caché) de lo ya consultado.

    Como el resultado es determinista, repetir una consulta no aporta
    información: se responde desde la caché y no se cobra.
    Crear un Evaluador nuevo para cada algoritmo.
    """

    def __init__(self, caso, presupuesto):
        if not isinstance(presupuesto, int) or presupuesto < 0:
            raise ValueError(f"El presupuesto debe ser un entero >= 0: {presupuesto}")
        self._caso = caso
        self.presupuesto = presupuesto
        self.consultas_nuevas = 0
        self.aciertos_cache = 0
        self._cache = {}                    # (config, t) -> 0 o 1
        self._por_configuracion = Counter()

    @property
    def n(self):
        return self._caso.n

    @property
    def tamanos(self):
        return self._caso.tamanos

    @property
    def restante(self):
        return self.presupuesto - self.consultas_nuevas

    @property
    def solicitudes(self):
        """Peticiones respondidas: nuevas + servidas desde la caché."""
        return self.consultas_nuevas + self.aciertos_cache

    def consultas_de(self, config):
        """m_j: consultas nuevas gastadas en la configuración."""
        return self._por_configuracion[tuple(config)]

    def evaluar(self, config, t):
        """Resultado de `config` en la instancia número t (0 <= t < n)."""
        config = tuple(config)
        validar(config, self.tamanos)
        if not 0 <= t < self.n:
            raise ValueError(f"Instancia {t} fuera de rango (n = {self.n})")

        clave = (config, t)
        if clave in self._cache:
            self.aciertos_cache += 1
            return self._cache[clave]

        if self.restante == 0:
            raise PresupuestoAgotado(f"Presupuesto de {self.presupuesto} consultas agotado")

        resultado = evaluar(self._caso, config, t)
        self._cache[clave] = resultado
        self.consultas_nuevas += 1
        self._por_configuracion[config] += 1
        return resultado
