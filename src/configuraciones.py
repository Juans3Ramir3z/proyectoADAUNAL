"""Espacio de configuraciones C.

Una configuración es una tupla de índices: (2, 0, 3, 5, 9) significa
"opción 2 de la categoría 0, opción 0 de la categoría 1, ...".
`tamanos` indica cuántas opciones tiene cada categoría: (k_1, ..., k_d).
"""

from itertools import product
from math import prod

# Elección del equipo (el enunciado no fija la distribución). 4*4*4*6*10 = 3840.
OPCIONES_POR_DEFECTO = (4, 4, 4, 6, 10)

CATEGORIAS = ("Rol", "Estrategia", "Formato", "Verificacion", "Recordatorio")


def _validar_tamanos(tamanos):
    if not tamanos or any(k < 1 for k in tamanos):
        raise ValueError(f"Cada categoría necesita al menos una opción: {tamanos}")


def contar(tamanos):
    """M = |C| = k_1 * k_2 * ... * k_d. Costo O(d)."""
    _validar_tamanos(tamanos)
    return prod(tamanos)


def generar(tamanos):
    """Recorre las M configuraciones en orden lexicográfico (producto cartesiano).

    Es un generador: entrega una a una, sin guardar las M en memoria.
    """
    _validar_tamanos(tamanos)
    return product(*(range(k) for k in tamanos))


def validar(config, tamanos):
    """Lanza ValueError si `config` no pertenece al espacio."""
    if len(config) != len(tamanos) or any(
        not 0 <= opcion < k for opcion, k in zip(config, tamanos)
    ):
        raise ValueError(f"Configuración {config} no válida para tamaños {tamanos}")


def identificador(config, tamanos):
    """Número único entre 0 y M-1 (base mixta, como convertir a decimal)."""
    validar(config, tamanos)
    numero = 0
    for opcion, k in zip(config, tamanos):
        numero = numero * k + opcion
    return numero


def desde_identificador(numero, tamanos):
    """Operación inversa de `identificador`."""
    if not 0 <= numero < contar(tamanos):
        raise ValueError(f"Identificador {numero} fuera de rango")
    config = []
    for k in reversed(tamanos):
        numero, opcion = divmod(numero, k)
        config.append(opcion)
    return tuple(reversed(config))
