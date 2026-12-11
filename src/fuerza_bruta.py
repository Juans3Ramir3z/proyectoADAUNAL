"""Fuerza bruta: evalúa TODAS las configuraciones en TODAS las instancias.

Es la referencia de correctitud. Con presupuesto suficiente hace
exactamente M * n consultas.
"""

from time import perf_counter

from src.configuraciones import generar
from src.evaluador import PresupuestoAgotado
from src.resultado import Resultado


def fuerza_bruta(evaluador):
    """Caja negra: solo usa `evaluador.evaluar`."""
    r = Resultado("fuerza_bruta")
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache
    inicio = perf_counter()
    termino = True
    try:
        for config in generar(evaluador.tamanos):          # M vueltas
            aciertos = 0
            for t in range(evaluador.n):                   # n vueltas
                aciertos += evaluador.evaluar(config, t)   # 1 consulta
            r.configuraciones_completas += 1
            r.registrar_mejora(config, aciertos)
    except PresupuestoAgotado:
        termino = False  # la configuración a medias se descarta

    r.tiempo_busqueda = perf_counter() - inicio
    r.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    r.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    r.cerrar(evaluador, termino)
    return r
