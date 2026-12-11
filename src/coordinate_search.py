"""Coordinate Search: búsqueda local cambiando UNA categoría a la vez.

Heurístico de caja negra. La muestra de n0 instancias es fija durante toda la
búsqueda y solo se aceptan mejoras estrictas.
"""

from time import perf_counter

from src.configuraciones import validar
from src.evaluador import PresupuestoAgotado
from src.muestreo import orden_de_muestra
from src.resultado import Resultado


def coordinate_search(evaluador, n0=None, inicial=None, max_pasadas=10,
                      semilla=0, traza=None):
    """n0: tamaño de la muestra fija (None = las n instancias).
    inicial: configuración de partida (None = todo ceros).
    max_pasadas: L, vueltas máximas por todas las categorías.
    """
    n = evaluador.n
    tamanos = evaluador.tamanos
    n0 = n if n0 is None else n0
    actual = tuple(inicial) if inicial is not None else (0,) * len(tamanos)
    validar(actual, tamanos)
    if not 1 <= n0 <= n:
        raise ValueError(f"n0 debe estar entre 1 y n = {n}: {n0}")
    if max_pasadas < 0:
        raise ValueError(f"max_pasadas no puede ser negativo: {max_pasadas}")

    r = Resultado("coordinate_search")
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache
    inicio = perf_counter()
    muestra = orden_de_muestra(n, semilla)[:n0]     # fija toda la búsqueda

    def puntuar(config):
        return sum(evaluador.evaluar(config, t) for t in muestra)

    def anotar(pasada, categoria, config, puntos):
        r.historial.append({"pasada": pasada, "categoria": categoria,
                            "configuracion": config, "aciertos": puntos})
        if traza:
            donde = "inicio" if categoria is None else f"pasada {pasada}, categoría {categoria}"
            traza(f"{donde}: {config} con {puntos}/{n0}")

    try:
        mejor = puntuar(actual)                     # evaluación inicial
    except PresupuestoAgotado:
        r.motivo_fin = "sin evaluación inicial"
    else:
        r.configuracion, r.aciertos, r.muestra = actual, mejor, n0
        anotar(0, None, actual, mejor)
        r.motivo_fin = "límite de pasadas"
        try:
            for pasada in range(1, max_pasadas + 1):
                r.pasadas = pasada
                hubo_mejora = False
                for i, k in enumerate(tamanos):     # cada categoría, en orden
                    base = r.configuracion
                    elegida = base
                    for opcion in range(k):
                        if opcion == base[i]:
                            continue                # ya está evaluada
                        vecina = base[:i] + (opcion,) + base[i + 1:]
                        puntos = puntuar(vecina)
                        if puntos > r.aciertos:     # mejora ESTRICTA
                            r.configuracion, r.aciertos = vecina, puntos
                            elegida = vecina
                    if elegida != base:
                        hubo_mejora = True
                        anotar(pasada, i, elegida, r.aciertos)
                if not hubo_mejora:                 # pasada completa sin cambios
                    r.motivo_fin = "convergencia"
                    break
        except PresupuestoAgotado:
            r.motivo_fin = "presupuesto"            # nunca cuenta como convergencia
            if r.configuracion != r.historial[-1]["configuracion"]:
                anotar(r.pasadas, None, r.configuracion, r.aciertos)

    if traza:
        traza(f"fin: {r.motivo_fin}")
    r.tiempo_busqueda = perf_counter() - inicio
    r.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    r.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    r.cerrar(evaluador, termino=False)              # un heurístico no certifica
    return r
