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


def successive_halving(evaluador, n0=2, semilla=0, traza=None, regla=None):
    """Ejecuta la eliminación sucesiva con la regla seleccionada."""
    if n0 < 1:
        raise ValueError(f"n0 debe ser al menos 1: {n0}")
    if regla not in (None, 1, 2, 3):
        raise ValueError("regla debe ser 1, 2 o 3")

    inicio = perf_counter()
    nuevas_antes = evaluador.consultas_nuevas
    cache_antes = evaluador.aciertos_cache
    n = evaluador.n
    orden = orden_de_muestra(n, semilla)
    configuraciones = list(generar(evaluador.tamanos))

    def torneo(activos, etiqueta=""):
        resultado = Resultado("successive_halving")
        aciertos = dict.fromkeys(activos, 0)
        vistas = 0

        while True:
            ronda = resultado.rondas
            muestra = min(n0 * 2 ** ronda, n)
            costo = len(activos) * (muestra - vistas)
            if costo > evaluador.restante:
                resultado.motivo_fin = "presupuesto" if ronda else "no iniciado"
                break

            for config in activos:
                for t in orden[vistas:muestra]:
                    aciertos[config] += evaluador.evaluar(config, t)

            vistas = muestra
            activos.sort(key=lambda config: (-aciertos[config], config))
            ganadora = activos[0]
            resultado.configuracion = ganadora
            resultado.aciertos = aciertos[ganadora]
            resultado.muestra = muestra
            resultado.rondas += 1
            resultado.historial.append({
                "ronda": ronda, "candidatos": len(activos), "muestra": muestra,
                "consultas": costo, "mejor": ganadora, "aciertos": aciertos[ganadora],
            })

            if traza:
                traza(f"{etiqueta}ronda {ronda}: {len(activos)} candidatos, "
                      f"{muestra} instancias; primero {ganadora} con "
                      f"{aciertos[ganadora]}/{muestra}")

            if muestra == n:
                resultado.motivo_fin = "muestra completa"
                if regla == 2:
                    finalistas = activos[:2]
                    if traza:
                        for config in finalistas:
                            traza(f"Finalista {config}: {aciertos[config]}/{n}")
                    resultado.configuracion = finalistas[0]
                break

            minimo = 2 if regla == 2 else 1
            activos = activos[:max(minimo, (len(activos) + 1) // 2)]
            if len(activos) == 1 and regla is None:
                resultado.motivo_fin = "un solo candidato"
                break

        return resultado

    if regla == 3 and len(configuraciones) > 1:
        mitad = len(configuraciones) // 2
        primera = torneo(configuraciones[:mitad], "Lista 1 | ")
        segunda = torneo(configuraciones[mitad:], "Lista 2 | ")
        completas = [r for r in (primera, segunda) if r.muestra == n]
        resultado = max(completas, key=lambda r: r.aciertos, default=primera)

        if traza:
            for numero, lista in enumerate((primera, segunda), 1):
                if lista.configuracion is not None:
                    traza(f"Ganadora lista {numero}: {lista.configuracion}, "
                          f"{lista.aciertos}/{lista.muestra}")

        resultado.historial = primera.historial + segunda.historial
        resultado.rondas = len(resultado.historial)
    else:
        resultado = torneo(configuraciones)

    if regla == 1 and resultado.muestra == n:
        while True:
            actual = resultado.configuracion
            vecinos = [
                actual[:i] + (opcion,) + actual[i + 1:]
                for i, tamano in enumerate(evaluador.tamanos)
                for opcion in range(tamano)
                if opcion != actual[i]
            ]
            costo = sum(n - evaluador.consultas_de(config) for config in vecinos)
            if costo > evaluador.restante:
                resultado.motivo_fin = "presupuesto"
                break

            mejor = actual
            mejor_puntaje = resultado.aciertos
            for vecino in vecinos:
                puntaje = sum(evaluador.evaluar(vecino, t) for t in orden)
                if puntaje > mejor_puntaje:
                    mejor, mejor_puntaje = vecino, puntaje

            if mejor == actual:
                break

            resultado.configuracion = mejor
            resultado.aciertos = mejor_puntaje
            if traza:
                traza(f"Mejora local: {mejor} con {mejor_puntaje}/{n}")

    resultado.tiempo_busqueda = perf_counter() - inicio
    resultado.consultas_nuevas = evaluador.consultas_nuevas - nuevas_antes
    resultado.consultas_reutilizadas = evaluador.aciertos_cache - cache_antes
    resultado.cerrar(evaluador, termino=False)
    return resultado