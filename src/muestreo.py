"""Orden en que los heurísticos miran las instancias."""

import random


def orden_de_muestra(n, semilla):
    """Permutación reproducible de 0..n-1. Costo O(n).

    Una muestra de tamaño m son los primeros m elementos, así que las muestras
    quedan ANIDADAS y todas las configuraciones ven las mismas instancias.
    Con semilla=None se usa el orden original del archivo.
    """
    orden = list(range(n))
    if semilla is not None:
        random.Random(f"muestra-{semilla}").shuffle(orden)
    return orden
