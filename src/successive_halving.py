"""Successive Halving: un torneo por eliminación (heurístico, caja negra).

Ronda r: cada candidato activo acumula n_r = min(n0 * 2^r, n) instancias y
sobrevive la mejor mitad (redondeando hacia arriba). Las muestras son anidadas:
en cada ronda solo se pagan las instancias NUEVAS.

Antecedente: Karnin, Koren y Somekh (2013), Sequential Halving. Su cota
probabilística NO se aplica a esta variante (muestras finitas y reutilizadas).
"""

from time import perf_counter

from src.configuraciones import generar
from src.muestreo import orden_de_muestra
from src.resultado import Resultado


def successive_halving(evaluador, n0=2, semilla=0, traza=None):
    """n0: instancias de la primera ronda. semilla: orden de las instancias."""
    if n0 < 1:
        raise ValueError(f"n0 debe ser al menos 1: {n0}")

    r = Resultado("successive_halving")
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache
    inicio = perf_counter()

    n = evaluador.n
    orden = orden_de_muestra(n, semilla)
    activos = list(generar(evaluador.tamanos))     # las M configuraciones
    aciertos = dict.fromkeys(activos, 0)            # acumulados
    vistas = 0                                      # n_(r-1)
    ronda = 0

    while True:
        muestra = min(n0 * 2 ** ronda, n)           # n_r
        costo = len(activos) * (muestra - vistas)   # M_r * (n_r - n_(r-1))

        # Una ronda se hace completa o no se hace: así todos los candidatos
        # se comparan con el mismo número de instancias.
        if costo > evaluador.restante:
            r.motivo_fin = "presupuesto" if ronda > 0 else "no iniciado"
            break

        for config in activos:
            for t in orden[vistas:muestra]:         # solo las nuevas
                aciertos[config] += evaluador.evaluar(config, t)
        vistas = muestra

        # Más aciertos primero; empate: orden lexicográfico
        activos.sort(key=lambda c: (-aciertos[c], c))
        r.historial.append({"ronda": ronda, "candidatos": len(activos),
                            "muestra": muestra, "consultas": costo,
                            "mejor": activos[0], "aciertos": aciertos[activos[0]]})
        if traza:
            traza(f"ronda {ronda}: {len(activos)} candidatos, {muestra} instancias "
                  f"cada uno, {costo} consultas nuevas; va primero {activos[0]} "
                  f"con {aciertos[activos[0]]}/{muestra}")

        if muestra == n:                            # ya no queda nada por ver
            r.motivo_fin = "muestra completa"
            break
        activos = activos[: (len(activos) + 1) // 2]  # techo de la mitad
        if len(activos) == 1:
            r.motivo_fin = "un solo candidato"
            break
        ronda += 1

    r.rondas = len(r.historial)
    if r.rondas:                                    # sin ronda completa no hay ganador
        r.configuracion = activos[0]
        r.aciertos = aciertos[activos[0]]
        r.muestra = vistas

    r.tiempo_busqueda = perf_counter() - inicio
    r.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    r.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    r.cerrar(evaluador, termino=False)              # un heurístico no certifica
    return r
