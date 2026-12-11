"""Backtracking con poda por cota superior.

El árbol: el nivel i decide la categoría i; cada rama es una opción.
Una hoja (nivel d) es una configuración completa.

NO es de caja negra: además del evaluador usa la información ESTRUCTURAL
(qué reglas cubre cada instrucción y qué reglas exige cada instancia) para
calcular cotas. Esa información no gasta consultas, pero sí tiempo, que se
cuenta aparte. Una cota solo sirve para DESCARTAR: la solución siempre sale
de una configuración evaluada con consultas pagadas.
"""

from time import perf_counter

from src.evaluador import PresupuestoAgotado
from src.resultado import Resultado


def uniones_restantes(cobertura):
    """resto[i] = todo lo que podrían cubrir las categorías i, i+1, ..., d-1.

    Preprocesamiento: se recorre cada opción una vez. Costo O(k_1 + ... + k_d).
    """
    d = len(cobertura)
    resto = [0] * (d + 1)               # resto[d] = nada
    for i in range(d - 1, -1, -1):      # de la última categoría a la primera
        union = resto[i + 1]
        for mascara in cobertura[i]:
            union |= mascara
        resto[i] = union
    return resto


def cota_superior(posibles, instancias):
    """Instancias cuyas reglas caben en `posibles`. Costo O(n)."""
    cota = 0
    for exigidas in instancias:
        if exigidas & ~posibles == 0:
            cota += 1
    return cota


def backtracking(evaluador, cobertura, instancias, poda_hojas=True, traza=None,
                 poda_ramas=True):
    """Busca la mejor configuración.

    evaluador:  para pagar las consultas de las hojas.
    cobertura:  cobertura[i][o] = máscara de la opción o de la categoría i.
    instancias: máscara de reglas exigidas por cada instancia.
    poda_hojas: abandonar una hoja cuando ya no puede superar a la mejor.
    traza:      función opcional que recibe una línea de texto por decisión.
    poda_ramas: calcular cotas y cortar ramas (False solo para experimentar).
    """
    if (tuple(len(c) for c in cobertura) != evaluador.tamanos
            or len(instancias) != evaluador.n):
        raise ValueError("La estructura no corresponde al caso del evaluador")

    r = Resultado("backtracking")
    d = len(cobertura)
    n = evaluador.n
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache

    def anotar(prefijo, texto):
        if traza:
            nombre = ",".join(map(str, prefijo)) or "raíz"
            traza(f"{'  ' * len(prefijo)}[{nombre}] {texto}")

    # --- Preprocesamiento ---
    inicio = perf_counter()
    resto = uniones_restantes(cobertura)
    hojas_bajo = [1] * (d + 1)          # hojas que cuelgan de un nodo del nivel i
    for i in range(d - 1, -1, -1):
        hojas_bajo[i] = hojas_bajo[i + 1] * len(cobertura[i])
    r.tiempo_preprocesamiento = perf_counter() - inicio

    def evaluar_hoja(config):
        r.hojas_visitadas += 1
        aciertos = 0
        for t in range(n):
            # Aunque acertara las n-t que faltan, ¿superaría a la mejor?
            if poda_hojas and r.aciertos is not None and aciertos + (n - t) <= r.aciertos:
                r.hojas_cortadas += 1
                anotar(config, f"hoja cortada tras {t} consultas: a lo sumo "
                               f"{aciertos + n - t} <= {r.aciertos}")
                return
            aciertos += evaluador.evaluar(config, t)
        r.configuraciones_completas += 1
        r.registrar_mejora(config, aciertos)
        anotar(config, f"hoja evaluada: {aciertos}/{n}; mejor = {r.aciertos}")

    def explorar(prefijo, cubierto):
        r.nodos_visitados += 1
        nivel = len(prefijo)

        if nivel == d:                  # caso base: configuración completa
            evaluar_hoja(prefijo)
            return

        if poda_ramas and r.aciertos is not None:  # solo con una solución previa
            cota = cota_superior(cubierto | resto[nivel], instancias)
            r.cotas_calculadas += 1
            r.comprobaciones_cota += n
            if cota <= r.aciertos:
                r.ramas_podadas += 1
                r.configuraciones_podadas += hojas_bajo[nivel]
                anotar(prefijo, f"PODA: cota {cota} <= mejor {r.aciertos}; "
                                f"se descartan {hojas_bajo[nivel]} configuraciones")
                return
            anotar(prefijo, f"cota {cota} > mejor {r.aciertos}: expandir")
        elif r.aciertos is None:
            anotar(prefijo, "sin solución todavía: expandir")
        else:
            anotar(prefijo, "poda de ramas desactivada: expandir")

        r.nodos_expandidos += 1
        for opcion, mascara in enumerate(cobertura[nivel]):
            explorar(prefijo + (opcion,), cubierto | mascara)  # llamada recursiva

    # --- Búsqueda ---
    inicio = perf_counter()
    termino = True
    try:
        explorar((), 0)
    except PresupuestoAgotado:
        termino = False
        if traza:
            traza("Presupuesto agotado: quedan ramas sin explorar")
    r.tiempo_busqueda = perf_counter() - inicio

    r.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    r.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    r.cerrar(evaluador, termino)
    return r
