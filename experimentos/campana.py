"""Campaña experimental. Todo lo que aquí se mide es sobre el evaluador SINTÉTICO.

Uso:
    python -m experimentos.campana            # los cuatro experimentos
    python -m experimentos.campana n m        # solo algunos
    (nombres: n, m, presupuesto, poda)

Cada fila de los CSV es una ejecución real. Las semillas están fijadas aquí
y no se descarta ningún resultado.

Metodología de tiempo: time.perf_counter alrededor del algoritmo, con el
recolector de basura desactivado durante la medición (como hace `timeit`).
La generación del caso, el cálculo del óptimo y la validación NO se miden.
"""

import csv
import gc
import json
import os
import platform
import sys
from time import perf_counter, strftime

from src.backtracking import backtracking
from src.configuraciones import generar
from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador, cobertura
from src.fuerza_bruta import fuerza_bruta
from src.instancias import generar_caso, generar_caso_satisfacible, generar_peor_caso
from src.reparto_uniforme import reparto_uniforme
from src.successive_halving import successive_halving
from src.validacion import aciertos_completos

CARPETA = "resultados/datos"
TAMANOS = (4, 4, 4, 6, 10)                       # M = 3840
VALORES_N = (10, 25, 50, 100, 150, 300, 600)
ESPACIOS = {32: (2, 2, 2, 2, 2), 144: (2, 2, 3, 3, 4), 256: (2, 2, 4, 4, 4),
            1024: (4, 4, 4, 4, 4), 3840: TAMANOS}
PRESUPUESTOS = (1000, 3840, 7680, 15360, 31380, 62760, 144000, 576000)
SEMILLAS = range(1, 11)
REPETICIONES = 3

ALEATORIOS = {
    "una_regla": (generar_caso, (1, 1)),
    "multiples_reglas": (generar_caso, (2, 3)),
    "una_regla_satisfacible": (generar_caso_satisfacible, (1, 1)),
    "multiples_satisfacible": (generar_caso_satisfacible, (2, 3)),
}

ALGORITMOS = {
    "fuerza_bruta": lambda ev, c: fuerza_bruta(ev),
    "backtracking": lambda ev, c: backtracking(ev, c.cobertura, c.instancias),
    "successive_halving": lambda ev, c: successive_halving(ev, n0=2, semilla=0),
    "coordinate_search": lambda ev, c: coordinate_search(ev, max_pasadas=10, semilla=0),
    "reparto_uniforme": lambda ev, c: reparto_uniforme(ev, semilla=0),
}

VARIANTES_PODA = {
    "fuerza_bruta": ALGORITMOS["fuerza_bruta"],
    "bt_solo_ramas": lambda ev, c: backtracking(ev, c.cobertura, c.instancias, poda_hojas=False),
    "bt_solo_hojas": lambda ev, c: backtracking(ev, c.cobertura, c.instancias, poda_ramas=False),
    "bt_ambas": ALGORITMOS["backtracking"],
}

COLUMNAS = [
    "experimento", "algoritmo", "escenario", "semilla", "repeticion", "M", "n", "d",
    "opciones", "B", "consultas_nuevas", "consultas_reutilizadas", "presupuesto_restante",
    "t_preprocesamiento_s", "t_busqueda_s", "t_total_s", "muestra", "precision_estimada",
    "precision_completa", "precision_optima", "brecha", "nodos_visitados", "ramas_podadas",
    "hojas_cortadas", "cotas_calculadas", "comprobaciones_cota", "rondas", "pasadas",
    "motivo_fin", "estado", "consultas_validacion",
]


def aciertos_optimos(caso):
    """Óptimo de referencia (validación, fuera de presupuesto). O(M*d + M*n)."""
    mejor = 0
    instancias = caso.instancias
    for cubiertas in {cobertura(caso, c) for c in generar(caso.tamanos)}:
        mejor = max(mejor, sum(1 for e in instancias if e & ~cubiertas == 0))
    return mejor


def medir(experimento, nombre, funcion, caso, B, escenario, semilla, repeticion, optimo):
    evaluador = Evaluador(caso, B)               # estado nuevo en cada ejecución
    gc.collect()
    gc.disable()
    inicio = perf_counter()
    r = funcion(evaluador, caso)
    total = perf_counter() - inicio
    gc.enable()

    # Sin ganadora las columnas de precisión quedan VACÍAS (no son cero)
    estimada = completa = brecha = ""
    muestra = ""
    validacion = 0
    if r.configuracion is not None:
        muestra = r.muestra or caso.n
        estimada = r.aciertos / muestra
        reales = aciertos_completos(caso, r.configuracion)
        completa = reales / caso.n
        brecha = (optimo - reales) / caso.n
        validacion = caso.n

    return {
        "experimento": experimento, "algoritmo": nombre, "escenario": escenario,
        "semilla": semilla, "repeticion": repeticion, "M": caso.M, "n": caso.n,
        "d": len(caso.tamanos), "opciones": "x".join(map(str, caso.tamanos)), "B": B,
        "consultas_nuevas": r.consultas_nuevas,
        "consultas_reutilizadas": r.consultas_reutilizadas,
        "presupuesto_restante": r.presupuesto_restante,
        "t_preprocesamiento_s": r.tiempo_preprocesamiento,
        "t_busqueda_s": r.tiempo_busqueda, "t_total_s": total,
        "muestra": muestra, "precision_estimada": estimada,
        "precision_completa": completa, "precision_optima": optimo / caso.n,
        "brecha": brecha, "nodos_visitados": r.nodos_visitados,
        "ramas_podadas": r.ramas_podadas, "hojas_cortadas": r.hojas_cortadas,
        "cotas_calculadas": r.cotas_calculadas,
        "comprobaciones_cota": r.comprobaciones_cota,
        "rondas": r.rondas, "pasadas": r.pasadas, "motivo_fin": r.motivo_fin,
        "estado": r.estado, "consultas_validacion": validacion,
    }


class Salida:
    """CSV que se va escribiendo fila por fila."""

    def __init__(self, nombre):
        os.makedirs(CARPETA, exist_ok=True)
        self.ruta = f"{CARPETA}/{nombre}.csv"
        self.archivo = open(self.ruta, "w", newline="", encoding="utf-8")
        self.escritor = csv.DictWriter(self.archivo, fieldnames=COLUMNAS)
        self.escritor.writeheader()
        self.filas = 0

    def agregar(self, fila):
        self.escritor.writerow(fila)
        self.archivo.flush()
        self.filas += 1

    def cerrar(self):
        self.archivo.close()
        print(f"{self.ruta}: {self.filas} filas", flush=True)


def experimento_n():
    """M = 3840 fijo, n creciente."""
    salida = Salida("exp_n")
    for n in VALORES_N:
        peor = generar_peor_caso(TAMANOS, n)
        for rep in range(1, REPETICIONES + 1):
            for nombre, funcion in ALGORITMOS.items():
                salida.agregar(medir("n", nombre, funcion, peor, peor.M * n,
                                     "peor_caso", 0, rep, 0))
        for semilla in range(1, 6):
            caso = generar_caso(semilla, n)
            optimo = aciertos_optimos(caso)
            for nombre in ("backtracking", "successive_halving", "coordinate_search"):
                salida.agregar(medir("n", nombre, ALGORITMOS[nombre], caso, caso.M * n,
                                     "una_regla", semilla, 1, optimo))
        print(f"  n = {n} listo ({strftime('%H:%M:%S')})", flush=True)
    salida.cerrar()


def experimento_m():
    """n = 150 fijo, M creciente."""
    salida = Salida("exp_m")
    for M, tamanos in ESPACIOS.items():
        peor = generar_peor_caso(tamanos, 150)
        assert peor.M == M
        for rep in range(1, REPETICIONES + 1):
            for nombre, funcion in ALGORITMOS.items():
                salida.agregar(medir("M", nombre, funcion, peor, M * 150,
                                     "peor_caso", 0, rep, 0))
        for semilla in range(1, 6):
            caso = generar_caso(semilla, 150, tamanos)
            optimo = aciertos_optimos(caso)
            for nombre, funcion in ALGORITMOS.items():
                salida.agregar(medir("M", nombre, funcion, caso, M * 150,
                                     "una_regla", semilla, 1, optimo))
        print(f"  M = {M} listo ({strftime('%H:%M:%S')})", flush=True)
    salida.cerrar()


def experimento_presupuesto():
    """M = 3840, n = 150: los cinco métodos con los mismos límites B."""
    salida = Salida("exp_presupuesto")
    for escenario, (generador, reglas) in ALEATORIOS.items():
        for semilla in SEMILLAS:
            caso = generador(semilla, 150, reglas_por_instancia=reglas)
            optimo = aciertos_optimos(caso)
            for B in PRESUPUESTOS:
                for nombre, funcion in ALGORITMOS.items():
                    salida.agregar(medir("presupuesto", nombre, funcion, caso, B,
                                         escenario, semilla, 1, optimo))
            print(f"  {escenario} semilla {semilla} listo ({strftime('%H:%M:%S')})", flush=True)
    salida.cerrar()


def experimento_poda():
    """Fuerza bruta contra las tres variantes de Backtracking."""
    salida = Salida("exp_poda")
    casos = [("peor_caso", 0, generar_peor_caso(TAMANOS, 150))]
    for escenario in ("una_regla", "multiples_reglas"):
        generador, reglas = ALEATORIOS[escenario]
        casos += [(escenario, s, generador(s, 150, reglas_por_instancia=reglas))
                  for s in SEMILLAS]
    for escenario, semilla, caso in casos:
        optimo = aciertos_optimos(caso)
        for nombre, funcion in VARIANTES_PODA.items():
            salida.agregar(medir("poda", nombre, funcion, caso, caso.M * caso.n,
                                 escenario, semilla, 1, optimo))
        print(f"  {escenario} semilla {semilla} listo ({strftime('%H:%M:%S')})", flush=True)
    salida.cerrar()


def guardar_entorno():
    datos = {
        "fecha": strftime("%Y-%m-%d %H:%M"),
        "python": sys.version.split()[0],
        "sistema": platform.platform(),
        "procesador": platform.processor(),
        "procesador_nombre": "AMD Ryzen 3 3250U with Radeon Graphics",
        "hilos_logicos": os.cpu_count(),
        "memoria_ram_gb": 5.9,
        "temporizador": "time.perf_counter",
        "recolector_de_basura": "desactivado durante cada medición",
    }
    os.makedirs(CARPETA, exist_ok=True)
    with open(f"{CARPETA}/entorno.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=1, ensure_ascii=False)


EXPERIMENTOS = {"n": experimento_n, "m": experimento_m,
                "presupuesto": experimento_presupuesto, "poda": experimento_poda}


def main():
    pedidos = sys.argv[1:] or list(EXPERIMENTOS)
    guardar_entorno()
    for nombre in pedidos:
        inicio = perf_counter()
        print(f"Experimento {nombre} ({strftime('%H:%M:%S')})", flush=True)
        EXPERIMENTOS[nombre]()
        print(f"  duración: {perf_counter() - inicio:.0f} s", flush=True)


if __name__ == "__main__":
    main()
