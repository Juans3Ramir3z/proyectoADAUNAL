"""Gráficas a partir de los CSV de la campaña (python -m experimentos.graficas).

Todo lo graficado sale de resultados/datos/*.csv, salvo las dos trazas
(convergencia de Coordinate Search y rondas de Successive Halving), que se
vuelven a ejecutar aquí con las mismas semillas y se guardan en historial.csv.

Barras verticales = mínimo y máximo observados (no son intervalos de confianza).
"""

import csv
import os
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador
from src.instancias import generar_caso
from src.successive_halving import successive_halving

DATOS = "resultados/datos"
SALIDA = "resultados/graficas"

# Cada algoritmo tiene siempre el mismo color, marcador y estilo de línea
ESTILO = {
    "fuerza_bruta": ("Fuerza bruta", "#2a78d6", "o", "-"),
    "backtracking": ("Backtracking", "#eb6834", "s", "--"),
    "successive_halving": ("Successive Halving", "#1baf7a", "^", "-"),
    "coordinate_search": ("Coordinate Search", "#eda100", "D", "-."),
    "reparto_uniforme": ("Reparto uniforme", "#4a3aa7", "v", ":"),
}
ESCENARIOS = {
    "una_regla": "Una regla por instancia",
    "multiples_reglas": "2 a 3 reglas por instancia",
    "una_regla_satisfacible": "Una regla, satisfacibles",
    "multiples_satisfacible": "2 a 3 reglas, satisfacibles",
}

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.grid": True, "grid.color": "#e4e4e0",
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2, "lines.markersize": 6, "legend.frameon": False,
    "figure.dpi": 100, "savefig.dpi": 200, "axes.axisbelow": True,
})


def leer(nombre):
    with open(f"{DATOS}/{nombre}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guardar(figura, nombre):
    os.makedirs(SALIDA, exist_ok=True)
    figura.tight_layout()
    figura.savefig(f"{SALIDA}/{nombre}.png")
    figura.savefig(f"{SALIDA}/{nombre}.svg")
    plt.close(figura)
    print(f"{SALIDA}/{nombre}.png")


def serie(filas, eje, columna, algoritmo, escenario, escala=1.0):
    """Para cada valor de `eje`: (x, media, mínimo, máximo) de `columna`."""
    grupos = {}
    for f in filas:
        if f["algoritmo"] == algoritmo and f["escenario"] == escenario and f[columna] != "":
            grupos.setdefault(int(f[eje]), []).append(float(f[columna]) * escala)
    return [(x, mean(v), min(v), max(v)) for x, v in sorted(grupos.items())]


def linea(ax, puntos, algoritmo, barras=True):
    if not puntos:
        return
    nombre, color, marcador, estilo = ESTILO[algoritmo]
    x = [p[0] for p in puntos]
    y = [p[1] for p in puntos]
    errores = [[p[1] - p[2] for p in puntos], [p[3] - p[1] for p in puntos]] if barras else None
    ax.errorbar(x, y, yerr=errores, label=nombre, color=color, marker=marcador,
                linestyle=estilo, capsize=3)


def tiempo(filas, eje, nombre_eje, nombre):
    figura, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8))
    for algoritmo in ESTILO:
        linea(a, serie(filas, eje, "t_total_s", algoritmo, "peor_caso"), algoritmo)
        linea(b, serie(filas, eje, "t_total_s", algoritmo, "una_regla"), algoritmo)
    a.set_title("Peor caso (3 repeticiones)")
    b.set_title("Una regla por instancia (5 semillas)")
    for ax in (a, b):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel(nombre_eje)
        ax.set_ylabel("tiempo total (s)")
        valores = sorted({int(f[eje]) for f in filas})
        ax.set_xticks(valores, [str(v) for v in valores], rotation=45)
        ax.minorticks_off()
    a.legend(fontsize=7, loc="upper left")
    a.set_ylim(top=a.get_ylim()[1] * (6 if eje == "n" else 1))
    guardar(figura, nombre)


def normalizado(filas_n, filas_m):
    """t / (M*n): si el tiempo es Theta(M*n) con d fijo, la curva se aplana."""
    figura, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, filas, eje, titulo in ((a, filas_n, "n", "M = 3840, n variable"),
                                   (b, filas_m, "M", "n = 150, M variable")):
        for algoritmo in ("fuerza_bruta", "backtracking"):
            puntos = []
            for x, media, minimo, maximo in serie(filas, eje, "t_total_s", algoritmo, "peor_caso"):
                producto = 3840 * x if eje == "n" else x * 150
                factor = 1e6 / producto
                puntos.append((x, media * factor, minimo * factor, maximo * factor))
            linea(ax, puntos, algoritmo)
        ax.set_xscale("log")
        valores = sorted({int(f[eje]) for f in filas})
        ax.set_xticks(valores, [str(v) for v in valores], rotation=45)
        ax.minorticks_off()
        ax.set_ylim(bottom=0)
        ax.set_xlabel(eje)
        ax.set_ylabel("t / (M·n)  (microsegundos)")
        ax.set_title(titulo)
    a.legend()
    guardar(figura, "03_tiempo_normalizado")


def consultas(filas_m):
    figura, ax = plt.subplots(figsize=(6.5, 4))
    for algoritmo in ESTILO:
        linea(ax, serie(filas_m, "M", "consultas_nuevas", algoritmo, "una_regla"), algoritmo)
    valores = sorted({int(f["M"]) for f in filas_m})
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(valores, [str(v) for v in valores])
    ax.minorticks_off()
    ax.set_xlabel("M (configuraciones)")
    ax.set_ylabel("consultas nuevas")
    ax.set_title("Consultas según M (n = 150, una regla, 5 semillas, B = M·n)")
    ax.legend(fontsize=8)
    guardar(figura, "04_consultas_vs_M")


def contra_presupuesto(filas, columna, etiqueta, titulo, nombre):
    figura, ejes = plt.subplots(2, 2, figsize=(9, 6.6), sharex=True, sharey=True)
    for ax, (escenario, subtitulo) in zip(ejes.flat, ESCENARIOS.items()):
        for algoritmo in ESTILO:
            linea(ax, serie(filas, "B", columna, algoritmo, escenario, 100), algoritmo,
                  barras=False)
        ax.set_xscale("log")
        ax.set_title(subtitulo)
    valores = sorted({int(f["B"]) for f in filas})
    for ax in ejes[1]:
        ax.set_xticks(valores, [f"{v:,}".replace(",", " ") for v in valores], rotation=60,
                      fontsize=7)
        ax.minorticks_off()
        ax.set_xlabel("presupuesto B (consultas)")
    for ax in ejes[:, 0]:
        ax.set_ylabel(etiqueta)
    manijas, nombres = ejes[0][0].get_legend_handles_labels()
    figura.legend(manijas, nombres, loc="lower center", ncol=5, fontsize=8)
    figura.suptitle(titulo, fontsize=10)
    figura.tight_layout(rect=(0, 0.05, 1, 0.97))
    os.makedirs(SALIDA, exist_ok=True)
    figura.savefig(f"{SALIDA}/{nombre}.png")
    figura.savefig(f"{SALIDA}/{nombre}.svg")
    plt.close(figura)
    print(f"{SALIDA}/{nombre}.png")


def uniforme_vs_adaptativo(filas):
    """Brecha semilla por semilla: puntos debajo de la diagonal favorecen a Halving."""
    presupuestos = (7680, 31380, 62760)
    figura, ejes = plt.subplots(1, 3, figsize=(9, 3.5), sharex=True, sharey=True)
    marcas = dict(zip(ESCENARIOS, ("o", "s", "^", "D")))
    tonos = dict(zip(ESCENARIOS, ("#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7")))
    tope = 0
    for ax, B in zip(ejes, presupuestos):
        brechas = {}
        for f in filas:
            if int(f["B"]) == B and f["brecha"] != "":
                clave = (f["escenario"], f["semilla"])
                brechas.setdefault(clave, {})[f["algoritmo"]] = 100 * float(f["brecha"])
        for escenario, etiqueta in ESCENARIOS.items():
            pares = [(v["reparto_uniforme"], v["successive_halving"])
                     for (e, _), v in brechas.items()
                     if e == escenario and "successive_halving" in v and "reparto_uniforme" in v]
            if pares:
                x, y = zip(*pares)
                tope = max(tope, max(x), max(y))
                ax.scatter(x, y, marker=marcas[escenario], color=tonos[escenario],
                           label=etiqueta, s=30, alpha=0.8)
        ax.set_title(f"B = {B:,}".replace(",", " "))
        ax.set_xlabel("brecha uniforme (puntos)")
    for ax in ejes:
        ax.plot([0, tope + 1], [0, tope + 1], color="#777770", linewidth=1, linestyle="--")
    ejes[0].set_ylabel("brecha Halving (puntos)")
    manijas, nombres = ejes[0].get_legend_handles_labels()
    figura.legend(manijas, nombres, loc="lower center", ncol=4, fontsize=8)
    figura.tight_layout(rect=(0, 0.08, 1, 1))
    os.makedirs(SALIDA, exist_ok=True)
    figura.savefig(f"{SALIDA}/07_uniforme_vs_halving.png")
    figura.savefig(f"{SALIDA}/07_uniforme_vs_halving.svg")
    plt.close(figura)
    print(f"{SALIDA}/07_uniforme_vs_halving.png")


def poda(filas):
    variantes = (("fuerza_bruta", "Fuerza bruta", "#2a78d6"),
                 ("bt_solo_ramas", "Solo poda de ramas", "#eb6834"),
                 ("bt_solo_hojas", "Solo poda de hojas", "#1baf7a"),
                 ("bt_ambas", "Ambas podas", "#4a3aa7"))
    escenarios = (("una_regla", "Una regla"), ("multiples_reglas", "2 a 3 reglas"),
                  ("peor_caso", "Peor caso"))
    figura, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8))
    ancho = 0.2
    for i, (variante, etiqueta, color) in enumerate(variantes):
        consultas_pct, tiempos = [], []
        for escenario, _ in escenarios:
            grupo = [f for f in filas
                     if f["algoritmo"] == variante and f["escenario"] == escenario]
            consultas_pct.append(mean(100 * int(f["consultas_nuevas"]) / int(f["B"])
                                      for f in grupo))
            tiempos.append(mean(float(f["t_total_s"]) for f in grupo))
        x = [j + (i - 1.5) * ancho for j in range(len(escenarios))]
        a.bar(x, consultas_pct, ancho * 0.9, label=etiqueta, color=color)
        b.bar(x, tiempos, ancho * 0.9, label=etiqueta, color=color)
    for ax in (a, b):
        ax.set_xticks(range(len(escenarios)), [e[1] for e in escenarios])
        ax.grid(axis="x", visible=False)
    a.set_ylabel("consultas (% de M·n)")
    a.set_title("Consultas usadas")
    b.set_ylabel("tiempo medio (s)")
    b.set_title("Tiempo")
    manijas, nombres = a.get_legend_handles_labels()
    figura.legend(manijas, nombres, loc="lower center", ncol=4, fontsize=8)
    figura.tight_layout(rect=(0, 0.08, 1, 1))
    os.makedirs(SALIDA, exist_ok=True)
    figura.savefig(f"{SALIDA}/08_efectividad_poda.png")
    figura.savefig(f"{SALIDA}/08_efectividad_poda.svg")
    plt.close(figura)
    print(f"{SALIDA}/08_efectividad_poda.png")


def trazas():
    """Convergencia de Coordinate Search y rondas de Halving (M = 3840, n = 150)."""
    registro = []
    figura, ax = plt.subplots(figsize=(6.5, 3.8))
    marcas = ("o", "s", "^", "D", "v")
    tonos = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#4a3aa7")
    for semilla, marca, tono in zip(range(1, 6), marcas, tonos):
        caso = generar_caso(semilla, 150)
        r = coordinate_search(Evaluador(caso, caso.M * caso.n), max_pasadas=10, semilla=0)
        y = [100 * h["aciertos"] / r.muestra if r.muestra else 100 * h["aciertos"] / caso.n
             for h in r.historial]
        ax.plot(range(len(y)), y, marker=marca, color=tono, label=f"semilla {semilla}")
        for paso, h in enumerate(r.historial):
            registro.append(["coordinate_search", semilla, paso, h["pasada"], "", h["aciertos"]])
    ax.set_xlabel("cambios aceptados (0 = configuración inicial)")
    ax.set_ylabel("precisión sobre la muestra (%)")
    ax.set_title("Coordinate Search: cada cambio aceptado mejora")
    ax.xaxis.get_major_locator().set_params(integer=True)
    ax.legend(fontsize=8)
    guardar(figura, "09_convergencia_coordinate")

    caso = generar_caso(1, 150)
    r = successive_halving(Evaluador(caso, caso.M * caso.n), n0=2, semilla=0)
    rondas = [h["ronda"] for h in r.historial]
    figura, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
    a.bar(rondas, [h["candidatos"] for h in r.historial], color="#1baf7a")
    a.set_yscale("log")
    a.set_ylabel("candidatas evaluadas")
    a.set_title("Candidatas por ronda")
    b.bar(rondas, [h["muestra"] for h in r.historial], color="#2a78d6")
    b.set_ylabel("instancias vistas por candidata")
    b.set_title("Muestra acumulada por ronda")
    for ax, clave in ((a, "candidatos"), (b, "muestra")):
        ax.set_xlabel("ronda")
        ax.set_xticks(rondas)
        ax.grid(axis="x", visible=False)
        for h in r.historial:
            ax.annotate(str(h[clave]), (h["ronda"], h[clave]), ha="center", va="bottom",
                        fontsize=7)
    guardar(figura, "10_rondas_halving")
    for h in r.historial:
        registro.append(["successive_halving", 1, h["ronda"], "", h["candidatos"], h["aciertos"]])

    with open(f"{DATOS}/historial.csv", "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["algoritmo", "semilla", "paso_o_ronda", "pasada", "candidatos",
                           "aciertos"])
        escritor.writerows(registro)


def main():
    filas_n, filas_m = leer("exp_n"), leer("exp_m")
    presupuesto = leer("exp_presupuesto")
    tiempo(filas_n, "n", "n (instancias), M = 3840", "01_tiempo_vs_n")
    tiempo(filas_m, "M", "M (configuraciones), n = 150", "02_tiempo_vs_M")
    normalizado(filas_n, filas_m)
    consultas(filas_m)
    contra_presupuesto(presupuesto, "precision_completa", "precisión completa (%)",
                       "Precisión de la configuración elegida (media de 10 semillas)",
                       "05_precision_vs_presupuesto")
    contra_presupuesto(presupuesto, "brecha", "brecha frente al óptimo (puntos)",
                       "Brecha respecto al óptimo (media de 10 semillas)",
                       "06_brecha_vs_presupuesto")
    uniforme_vs_adaptativo(presupuesto)
    poda(leer("exp_poda"))
    trazas()


if __name__ == "__main__":
    main()
