"""¿Las instancias generadas son triviales o imposibles? ¿Por qué?

Es validación experimental: mira todas las respuestas, fuera de cualquier
presupuesto de búsqueda. Costo por caso: O(M*d + M*n).

Uso: python -m experimentos.verificar_instancias
"""

import csv
import os
from statistics import median

from src.configuraciones import generar
from src.evaluador import cobertura
from src.instancias import generar_caso, generar_caso_satisfacible
from src.validacion import clasificar_instancias

SEMILLAS = range(1, 11)   # fijas: no se descarta ninguna
N = 150
ESCENARIOS = {
    "una_regla": (generar_caso, (1, 1)),
    "multiples_reglas": (generar_caso, (2, 3)),
    "una_regla_satisfacible": (generar_caso_satisfacible, (1, 1)),
    "multiples_satisfacible": (generar_caso_satisfacible, (2, 3)),
}
SALIDA = "resultados/datos/verificacion_instancias.csv"


def analizar(caso):
    coberturas = [cobertura(caso, c) for c in generar(caso.tamanos)]
    aciertos_por_config = [0] * len(coberturas)
    triviales = 0
    for exigidas in caso.instancias:
        cumplen = 0
        for j, cubiertas in enumerate(coberturas):
            if exigidas & ~cubiertas == 0:
                aciertos_por_config[j] += 1
                cumplen += 1
        triviales += cumplen == len(coberturas)   # todas la resuelven
    clases = clasificar_instancias(caso)
    return {
        "acc_minima": min(aciertos_por_config) / caso.n,
        "acc_mediana": median(aciertos_por_config) / caso.n,
        "acc_optima": max(aciertos_por_config) / caso.n,
        "frac_sin_regla": clases["sin_regla"] / caso.n,
        "frac_incompatibles": clases["incompatibles"] / caso.n,
        "frac_triviales": triviales / caso.n,
        "consultas_validacion": caso.M * caso.n,
    }


def main():
    filas = []
    for escenario, (generador, reglas) in ESCENARIOS.items():
        for semilla in SEMILLAS:
            caso = generador(semilla, N, reglas_por_instancia=reglas)
            filas.append({"escenario": escenario, "semilla": semilla,
                          "M": caso.M, "n": caso.n, **analizar(caso)})

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)

    for escenario in ESCENARIOS:
        grupo = [f for f in filas if f["escenario"] == escenario]
        print(f"{escenario} ({len(grupo)} semillas)")
        for clave in ("acc_mediana", "acc_optima", "frac_sin_regla",
                      "frac_incompatibles", "frac_triviales"):
            valores = [f[clave] for f in grupo]
            print(f"  {clave}: entre {min(valores):.1%} y {max(valores):.1%}")
    print(f"Datos en {SALIDA}")


if __name__ == "__main__":
    main()
