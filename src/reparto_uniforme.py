"""Reparto uniforme: la misma cantidad de preguntas para todas (línea base).

Con presupuesto B cada configuración recibe q = B // M instancias y las
r = B % M que sobran van, de a una, a configuraciones elegidas al azar con
semilla. Nadie recibe más de n. Heurístico de caja negra, sin adaptación.

Comparación entre muestras de tamaño distinto (q o q+1): gana la mayor
PROPORCIÓN de aciertos; empate: más observaciones; después, orden
lexicográfico.
"""

import random
from time import perf_counter

from src.configuraciones import contar, generar
from src.muestreo import orden_de_muestra
from src.resultado import Resultado


def reparto_uniforme(evaluador, semilla=0, traza=None):
    r = Resultado("reparto_uniforme")
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache
    inicio = perf_counter()

    n = evaluador.n
    M = contar(evaluador.tamanos)
    total = min(evaluador.restante, M * n)          # no tiene sentido pasar de M*n
    q, sobran = divmod(total, M)
    azar = random.Random(f"residuo-{0 if semilla is None else semilla}")
    con_una_mas = set(azar.sample(range(M), sobran))
    orden = orden_de_muestra(n, semilla)

    for numero, config in enumerate(generar(evaluador.tamanos)):
        m = q + (1 if numero in con_una_mas else 0)  # m_j
        if m == 0:
            continue                                  # sin evidencia: no compite
        aciertos = sum(evaluador.evaluar(config, t) for t in orden[:m])
        if m == n:
            r.configuraciones_completas += 1
        # Compara aciertos/m con enteros: a/m > b/p  <=>  a*p > b*m
        if (r.configuracion is None
                or aciertos * r.muestra > r.aciertos * m
                or (aciertos * r.muestra == r.aciertos * m and m > r.muestra)):
            r.configuracion, r.aciertos, r.muestra = config, aciertos, m

    r.motivo_fin = "presupuesto repartido" if total else "no iniciado"
    if traza:
        traza(f"{M} configuraciones: {sobran} reciben {q + 1} y {M - sobran} reciben {q}")
    r.tiempo_busqueda = perf_counter() - inicio
    r.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    r.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    r.cerrar(evaluador, termino=False)              # un heurístico no certifica
    return r
