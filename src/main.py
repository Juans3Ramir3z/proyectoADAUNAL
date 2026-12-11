"""Programa de consola.

Ejemplos:
    python -m src.main --caso casos/ejemplo_manual.json --config 0,0
    python -m src.main --semilla 1 --n 150
    python -m src.main --semilla 1 --n 150 --reglas 2 3 --guardar casos/multiples.json
    python -m src.main --caso casos/ejemplo_manual.json --algoritmo backtracking --traza
    python -m src.main --caso casos/una_regla_s1.json --algoritmo comparar
    python -m src.main --caso casos/una_regla_s1.json --algoritmo halving --n0 2 --traza
    python -m src.main --caso casos/optimo_local.json --algoritmo coordinate --inicial 1,0 --traza
    python -m src.main --caso casos/una_regla_s1.json --algoritmo uniforme --presupuesto 31380
"""

import argparse
import sys

from src.backtracking import backtracking
from src.configuraciones import OPCIONES_POR_DEFECTO
from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador, PresupuestoAgotado
from src.fuerza_bruta import fuerza_bruta
from src.instancias import (a_nombres, cargar_caso, generar_caso,
                            generar_caso_satisfacible, guardar_caso)
from src.reparto_uniforme import reparto_uniforme
from src.resultado import OPTIMO_CERTIFICADO
from src.successive_halving import successive_halving
from src.validacion import aciertos_completos

MAX_FILAS = 20  # instancias que se muestran una por una

# nombre en la consola -> nombre del algoritmo
ALGORITMOS = {
    "fuerza_bruta": "fuerza_bruta",
    "backtracking": "backtracking",
    "halving": "successive_halving",
    "coordinate": "coordinate_search",
    "uniforme": "reparto_uniforme",
}


def leer_argumentos():
    p = argparse.ArgumentParser(description="Configuración de prompts (modelo sintético)")
    p.add_argument("--caso", help="archivo JSON con el caso; si se omite, se genera")
    p.add_argument("--semilla", type=int, default=1)
    p.add_argument("--n", type=int, default=150, help="número de instancias")
    p.add_argument("--opciones", type=int, nargs="+", default=list(OPCIONES_POR_DEFECTO),
                   help="opciones por categoría, p. ej. --opciones 4 4 4 6 10")
    p.add_argument("--reglas", type=int, nargs=2, default=[1, 1], metavar=("MIN", "MAX"),
                   help="reglas que exige cada instancia")
    p.add_argument("--guardar", help="guardar el caso en este archivo JSON")
    p.add_argument("--config", help="configuración a evaluar, p. ej. 0,1,2,3,4")
    p.add_argument("--satisfacibles", action="store_true",
                   help="al generar: toda instancia la resuelve alguna configuración")
    p.add_argument("--algoritmo", choices=[*ALGORITMOS, "comparar"])
    p.add_argument("--traza", action="store_true",
                   help="mostrar las decisiones paso a paso (usar con casos pequeños)")
    p.add_argument("--n0", type=int,
                   help="muestra inicial (halving: 2 por defecto) o fija (coordinate: n)")
    p.add_argument("--pasadas", type=int, default=10, help="máximo de pasadas (coordinate)")
    p.add_argument("--inicial", help="configuración inicial (coordinate), p. ej. 0,0,0,0,0")
    p.add_argument("--semilla-muestra", type=int, default=0,
                   help="orden en que los heurísticos miran las instancias")
    p.add_argument("--sin-barajar", action="store_true",
                   help="usar las instancias en el orden del archivo")
    p.add_argument("--regla", type=int, choices=[1, 2, 3], default=0,
                   help="regla de la sustentación individual (se omite = algoritmo original)")
    p.add_argument("--presupuesto", type=int,
                   help="B; por defecto n con --config y M*n con --algoritmo")
    return p.parse_args()


def mostrar_resumen(caso):
    print("Evaluador SINTÉTICO (simulación, no es un LLM real)")
    print(f"Categorías: d = {len(caso.tamanos)}, opciones = {caso.tamanos}")
    print(f"Configuraciones: M = {caso.M}")
    print(f"Instancias: n = {caso.n}")
    print(f"Reglas: R = {len(caso.reglas)}")
    print(f"Evaluación exhaustiva: M*n = {caso.M * caso.n} consultas")


def evaluar_configuracion(caso, config, presupuesto):
    evaluador = Evaluador(caso, presupuesto)
    aciertos = evaluadas = 0

    print(f"\nConfiguración {config}, presupuesto B = {presupuesto}")
    for categoria, opcion in enumerate(config[: len(caso.tamanos)]):
        if 0 <= opcion < caso.tamanos[categoria]:
            cubre = a_nombres(caso.cobertura[categoria][opcion], caso.reglas)
            print(f"  {caso.categorias[categoria]}[{opcion}] cubre {cubre}")

    for t in range(caso.n):
        try:
            resultado = evaluador.evaluar(config, t)
        except PresupuestoAgotado:
            break
        aciertos += resultado
        evaluadas += 1
        if t < MAX_FILAS:
            exige = a_nombres(caso.instancias[t], caso.reglas)
            print(f"  instancia {t}: exige {exige} -> {resultado}")

    if caso.n > MAX_FILAS and evaluadas > MAX_FILAS:
        print(f"  ... ({evaluadas - MAX_FILAS} instancias más)")

    if evaluadas == 0:
        print("Sin evidencia: no se pudo hacer ninguna consulta.")
    elif evaluadas < caso.n:
        print(f"Evaluación INCOMPLETA: {aciertos} aciertos en {evaluadas} de {caso.n} instancias")
    else:
        print(f"Aciertos: {aciertos} de {caso.n}")
        print(f"Precisión: {aciertos / caso.n:.1%}")
    print(f"Consultas usadas: {evaluador.consultas_nuevas}; restantes: {evaluador.restante}")


def leer_configuracion(texto):
    return tuple(int(x) for x in texto.split(","))


def ejecutar_algoritmo(caso, nombre, presupuesto, args):
    # Un Evaluador NUEVO por algoritmo: ni caché ni presupuesto compartidos.
    evaluador = Evaluador(caso, presupuesto)
    traza = print if args.traza else None
    semilla = None if args.sin_barajar else args.semilla_muestra
    if nombre == "fuerza_bruta":
        return fuerza_bruta(evaluador)
    if nombre == "backtracking":
        return backtracking(evaluador, caso.cobertura, caso.instancias, traza=traza)
    if nombre == "halving":
        n0 = 2 if args.n0 is None else args.n0
        return successive_halving(evaluador, n0=n0, semilla=semilla, traza=traza)
    if nombre == "coordinate":
        inicial = leer_configuracion(args.inicial) if args.inicial else None
        return coordinate_search(evaluador, n0=args.n0, inicial=inicial,
                                 max_pasadas=args.pasadas, semilla=semilla, traza=traza,
                                 regla=args.regla)
    return reparto_uniforme(evaluador, semilla=semilla, traza=traza)


def mostrar_resultado(caso, r):
    """Imprime el resultado y devuelve los aciertos de la validación posterior."""
    exacto = r.algoritmo in ("fuerza_bruta", "backtracking")
    print(f"Estado: {r.estado}")
    if r.motivo_fin:
        print(f"Motivo de parada: {r.motivo_fin}")
    if r.configuracion is None:
        print("Sin ganadora: el presupuesto no alcanzó para tener evidencia suficiente.")
    else:
        print(f"Mejor configuración: {r.configuracion}")
        if exacto:
            print(f"Aciertos: {r.aciertos} de {caso.n} ({r.aciertos / caso.n:.1%})")
        elif r.muestra == caso.n:
            print(f"Completo durante la búsqueda: {r.aciertos} de {caso.n} instancias "
                  f"({r.aciertos / caso.n:.1%})")
        else:
            print(f"Estimado en la búsqueda: {r.aciertos} de {r.muestra} instancias "
                  f"({r.aciertos / r.muestra:.1%})")
    print(f"Consultas nuevas: {r.consultas_nuevas}")
    print(f"Consultas reutilizadas: {r.consultas_reutilizadas}")
    print(f"Presupuesto restante: {r.presupuesto_restante}")
    if exacto:
        print(f"Configuraciones evaluadas completas: {r.configuraciones_completas} de {caso.M}")
    if r.algoritmo == "backtracking":
        print(f"Nodos visitados: {r.nodos_visitados}")
        print(f"  internos expandidos: {r.nodos_expandidos}")
        print(f"  ramas podadas: {r.ramas_podadas}")
        print(f"  hojas visitadas: {r.hojas_visitadas} (cortadas antes de terminar: "
              f"{r.hojas_cortadas})")
        print(f"Configuraciones descartadas por poda de ramas: {r.configuraciones_podadas}")
        print(f"Cotas calculadas: {r.cotas_calculadas}")
        print(f"Comprobaciones de instancias en cotas: {r.comprobaciones_cota}")
        print(f"Tiempo de preprocesamiento: {r.tiempo_preprocesamiento * 1000:.3f} ms")
    if r.algoritmo == "successive_halving":
        print(f"Rondas: {r.rondas}")
    if r.algoritmo == "coordinate_search":
        print(f"Pasadas: {r.pasadas}")
    print(f"Tiempo de búsqueda: {r.tiempo_busqueda * 1000:.3f} ms")
    if r.configuracion is None:
        return None
    real = aciertos_completos(caso, r.configuracion)  # NO influye en la elección
    print(f"Validación posterior: {real} de {caso.n} ({real / caso.n:.1%})")
    print(f"Consultas de validación (aparte): {caso.n}")
    return real


def ejecutar_busqueda(caso, args, presupuesto):
    nombres = list(ALGORITMOS) if args.algoritmo == "comparar" else [args.algoritmo]
    resultados = []
    for nombre in nombres:
        print(f"\n=== {ALGORITMOS[nombre]} (B = {presupuesto}) ===")
        r = ejecutar_algoritmo(caso, nombre, presupuesto, args)
        resultados.append((r, mostrar_resultado(caso, r)))

    if args.algoritmo != "comparar":
        return
    fb, bt = resultados[0][0], resultados[1][0]
    print("\n=== Comparación de los exactos ===")
    if fb.estado == bt.estado == OPTIMO_CERTIFICADO:
        print(f"Mismo valor óptimo: {'sí' if fb.aciertos == bt.aciertos else 'NO'}")
        ahorro = 1 - bt.consultas_nuevas / fb.consultas_nuevas
        print(f"Consultas ahorradas por Backtracking: "
              f"{fb.consultas_nuevas - bt.consultas_nuevas} ({ahorro:.1%})")
    else:
        print("No se comparan óptimos: al menos uno no quedó certificado.")

    optimo = next((r.aciertos for r, _ in resultados
                   if r.estado == OPTIMO_CERTIFICADO), None)
    print("\n=== Tabla resumen (validación posterior, fuera del presupuesto) ===")
    print(f"{'algoritmo':<20}{'consultas':>10}{'validado':>11}{'brecha':>9}  estado")
    for r, real in resultados:
        validado = "-" if real is None else f"{real}/{caso.n}"
        brecha = "-" if real is None or optimo is None else f"{(optimo - real) / caso.n:.1%}"
        print(f"{r.algoritmo:<20}{r.consultas_nuevas:>10}{validado:>11}{brecha:>9}  {r.estado}")


def main():
    # Para que las tildes se vean bien en la consola de Windows
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = leer_argumentos()
    try:
        if args.caso:
            caso = cargar_caso(args.caso)
        else:
            generador = generar_caso_satisfacible if args.satisfacibles else generar_caso
            caso = generador(args.semilla, args.n, tuple(args.opciones), tuple(args.reglas))
        mostrar_resumen(caso)
        if args.guardar:
            guardar_caso(caso, args.guardar)
            print(f"Caso guardado en {args.guardar}")
        if args.algoritmo:
            presupuesto = caso.M * caso.n if args.presupuesto is None else args.presupuesto
            ejecutar_busqueda(caso, args, presupuesto)
        if args.config:
            config = leer_configuracion(args.config)
            presupuesto = caso.n if args.presupuesto is None else args.presupuesto
            evaluar_configuracion(caso, config, presupuesto)
    except (ValueError, OSError, KeyError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
