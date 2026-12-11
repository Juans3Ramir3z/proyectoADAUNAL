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
                      semilla=0, traza=None, regla=0):
    """n0: tamaño de la muestra fija (None = las n instancias).
    inicial: configuración de partida (None = todo ceros).
    max_pasadas: L, vueltas máximas por todas las categorías.
    regla: 0 = original; 1 = prueba extra en cualquier ranura al terminar la pasada;
           2 = seguir los dos mejores índices; 3 = ranuras en dos grupos.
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

    def vecinas(config, i):
        """Todas las opciones de la ranura i, con las otras ranuras fijas."""
        return [config[:i] + (opcion,) + config[i + 1:] for opcion in range(tamanos[i])]

    def probar(config):
        """Puntúa y, si mejora estrictamente, la guarda como la mejor."""
        puntos = puntuar(config)
        if puntos > r.aciertos:
            r.configuracion, r.aciertos = config, puntos
        return puntos

    def regla_2():
        """En cada ranura se guardan los dos mejores índices y se siguen ambos."""
        for pasada in range(1, max_pasadas + 1):
            r.pasadas = pasada
            antes = r.aciertos
            caminos = [r.configuracion]
            for i in range(len(tamanos)):
                siguientes = []
                for camino in caminos:
                    # Más aciertos primero; empate: se prefiere no mover la ranura
                    orden = sorted(vecinas(camino, i),
                                   key=lambda v: (-probar(v), v != camino, v))
                    siguientes += orden[:2]
                caminos = siguientes
                anotar(pasada, i, r.configuracion, r.aciertos)
            if r.aciertos == antes:
                r.motivo_fin = "convergencia"
                return

    def regla_3():
        """Dos grupos de ranuras: se busca en uno con el otro fijo en el inicio."""
        mitad = (len(tamanos) + 1) // 2
        convergio = True
        for grupo in (range(mitad), range(mitad, len(tamanos))):
            config, puntos = actual, mejor          # ambos grupos parten del inicio
            hubo_mejora = True
            pasada = 0
            while hubo_mejora and pasada < max_pasadas:
                pasada += 1
                hubo_mejora = False
                for i in grupo:
                    for vecina in vecinas(config, i):
                        p = probar(vecina)
                        if p > puntos:
                            config, puntos, hubo_mejora = vecina, p, True
            r.pasadas += pasada
            convergio = convergio and not hubo_mejora
            if traza:
                traza(f"grupo de ranuras {list(grupo)}: mejor {config} con {puntos}/{n0}")
        if convergio:
            r.motivo_fin = "convergencia"

    try:
        mejor = puntuar(actual)                     # evaluación inicial
    except PresupuestoAgotado:
        r.motivo_fin = "sin evaluación inicial"
    else:
        r.configuracion, r.aciertos, r.muestra = actual, mejor, n0
        anotar(0, None, actual, mejor)
        r.motivo_fin = "límite de pasadas"
        try:
            if regla == 2:
                regla_2()
            elif regla == 3:
                regla_3()
            # Las reglas 2 y 3 ya buscaron; la original y la regla 1 usan este ciclo
            for pasada in range(1, max_pasadas + 1) if regla in (0, 1) else ():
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
                if regla == 1:                      # índice nuevo en CUALQUIER ranura
                    antes = r.aciertos
                    base = r.configuracion
                    for i in range(len(tamanos)):
                        for vecina in vecinas(base, i):
                            probar(vecina)
                    if r.aciertos > antes:
                        hubo_mejora = True
                        anotar(pasada, "cualquiera", r.configuracion, r.aciertos)
                    elif traza:
                        traza(f"pasada {pasada}, regla 1: ningún índice nuevo sube")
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
