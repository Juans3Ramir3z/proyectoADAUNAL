"""Tablas resumen de la campaña (python -m experimentos.resumen).

Lee los CSV y escribe resultados/datos/resumen.md. Todas las cifras del
informe y de la guía salen de aquí. También hace controles de consistencia y
termina con error si alguno falla.
"""

from statistics import mean

from experimentos.graficas import DATOS, ESCENARIOS, ESTILO, leer


def tabla(encabezado, filas):
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    lineas += ["| " + " | ".join(str(c) for c in f) + " |" for f in filas]
    return "\n".join(lineas) + "\n"


def grupo(filas, **filtro):
    return [f for f in filas if all(str(f[k]) == str(v) for k, v in filtro.items())]


def media(filas, columna, escala=1.0):
    valores = [float(f[columna]) * escala for f in filas if f[columna] != ""]
    return mean(valores) if valores else None


def num(valor, decimales=2):
    return "—" if valor is None else f"{valor:.{decimales}f}"


def controles(n, m, presupuesto, poda):
    """Afirmaciones que deben cumplirse en TODAS las filas."""
    revisadas = 0
    for f in n + m + presupuesto + poda:
        revisadas += 1
        assert int(f["consultas_nuevas"]) <= int(f["B"]), ("excede B", f)
        assert int(f["consultas_nuevas"]) + int(f["presupuesto_restante"]) == int(f["B"]), f
        if f["brecha"] != "":
            assert float(f["brecha"]) >= -1e-12, ("supera el óptimo", f)
        else:
            assert f["estado"] == "SIN SOLUCIÓN", f
        if f["estado"] == "ÓPTIMO CERTIFICADO":
            assert f["algoritmo"] in ("fuerza_bruta", "backtracking") or \
                f["algoritmo"].startswith("bt_"), f
            if f["escenario"] != "peor_caso":
                assert abs(float(f["brecha"])) < 1e-12, ("certificado no óptimo", f)
    for f in grupo(presupuesto, algoritmo="successive_halving"):
        if int(f["B"]) < 7680:
            assert f["motivo_fin"] == "no iniciado" and f["brecha"] == "", f
        if int(f["B"]) >= 31380:
            assert int(f["consultas_nuevas"]) == 31380, f
    return revisadas


def main():
    n, m = leer("exp_n"), leer("exp_m")
    presupuesto, poda = leer("exp_presupuesto"), leer("exp_poda")
    revisadas = controles(n, m, presupuesto, poda)
    partes = ["# Resumen de la campaña (generado por experimentos/resumen.py)\n",
              f"Filas revisadas por los controles de consistencia: {revisadas}. "
              "Ningún algoritmo excedió B.\n",
              f"Filas por archivo: exp_n {len(n)}, exp_m {len(m)}, "
              f"exp_presupuesto {len(presupuesto)}, exp_poda {len(poda)}.\n"]

    partes.append("\n## T1. Tiempo en el peor caso según n (M = 3840), segundos, media de 3\n")
    filas = []
    for v in sorted({int(f["n"]) for f in n}):
        filas.append([v] + [num(media(grupo(n, n=v, escenario="peor_caso", algoritmo=a),
                                      "t_total_s"), 3) for a in ESTILO])
    partes.append(tabla(["n"] + [e[0] for e in ESTILO.values()], filas))

    partes.append("\n## T2. Tiempo en el peor caso según M (n = 150), segundos, media de 3\n")
    filas = []
    for v in sorted({int(f["M"]) for f in m}):
        opciones = grupo(m, M=v)[0]["opciones"]
        filas.append([v, opciones] +
                     [num(media(grupo(m, M=v, escenario="peor_caso", algoritmo=a),
                                "t_total_s"), 3) for a in ESTILO])
    partes.append(tabla(["M", "opciones"] + [e[0] for e in ESTILO.values()], filas))

    partes.append("\n## T3. Tiempo normalizado t/(M·n) en el peor caso, microsegundos\n")
    filas = []
    for v in sorted({int(f["n"]) for f in n}):
        filas.append([f"M=3840, n={v}"] +
                     [num(media(grupo(n, n=v, escenario="peor_caso", algoritmo=a),
                                "t_total_s", 1e6 / (3840 * v)), 3)
                      for a in ("fuerza_bruta", "backtracking")])
    for v in sorted({int(f["M"]) for f in m}):
        filas.append([f"M={v}, n=150"] +
                     [num(media(grupo(m, M=v, escenario="peor_caso", algoritmo=a),
                                "t_total_s", 1e6 / (v * 150)), 3)
                      for a in ("fuerza_bruta", "backtracking")])
    partes.append(tabla(["tamaño", "Fuerza bruta", "Backtracking"], filas))

    partes.append("\n## T4. Una regla, M = 3840, B = M·n, medias de 5 semillas, según n\n")
    filas = []
    for v in sorted({int(f["n"]) for f in n}):
        for a in ("backtracking", "successive_halving", "coordinate_search"):
            g = grupo(n, n=v, escenario="una_regla", algoritmo=a)
            filas.append([v, ESTILO[a][0], num(media(g, "consultas_nuevas"), 0),
                          num(media(g, "t_total_s"), 3), num(media(g, "brecha", 100))])
    partes.append(tabla(["n", "algoritmo", "consultas", "tiempo (s)", "brecha (puntos)"], filas))

    partes.append("\n## T5. Una regla, n = 150, B = M·n, medias de 5 semillas, según M\n")
    filas = []
    for v in sorted({int(f["M"]) for f in m}):
        for a in ESTILO:
            g = grupo(m, M=v, escenario="una_regla", algoritmo=a)
            filas.append([v, ESTILO[a][0], num(media(g, "consultas_nuevas"), 0),
                          num(media(g, "t_total_s"), 3), num(media(g, "brecha", 100))])
    partes.append(tabla(["M", "algoritmo", "consultas", "tiempo (s)", "brecha (puntos)"], filas))

    partes.append("\n## T6. Experimento de presupuesto (M = 3840, n = 150, 10 semillas)\n")
    for escenario, titulo in ESCENARIOS.items():
        partes.append(f"\n### {titulo}\n")
        filas = []
        for B in sorted({int(f["B"]) for f in presupuesto}):
            for a in ESTILO:
                g = grupo(presupuesto, escenario=escenario, B=B, algoritmo=a)
                con = [f for f in g if f["brecha"] != ""]
                brechas = [100 * float(f["brecha"]) for f in con]
                optimas = sum(1 for b in brechas if b < 1e-9)
                filas.append([
                    B, ESTILO[a][0], num(media(g, "consultas_nuevas"), 0),
                    f"{len(con)}/{len(g)}",
                    num(media(con, "precision_completa", 100), 1),
                    num(mean(brechas)) if brechas else "—",
                    num(max(brechas)) if brechas else "—",
                    f"{optimas}/{len(g)}",
                ])
        partes.append(tabla(["B", "algoritmo", "consultas usadas", "con solución",
                             "precisión (%)", "brecha media", "brecha máxima",
                             "alcanza el óptimo"], filas))

    partes.append("\n## T7. Halving contra uniforme, semilla por semilla (4 escenarios x 10)\n")
    filas = []
    for B in sorted({int(f["B"]) for f in presupuesto}):
        gana = empata = pierde = 0
        for f in grupo(presupuesto, B=B, algoritmo="successive_halving"):
            u = grupo(presupuesto, B=B, algoritmo="reparto_uniforme",
                      escenario=f["escenario"], semilla=f["semilla"])[0]
            if f["brecha"] == "" or u["brecha"] == "":
                continue
            d = float(u["brecha"]) - float(f["brecha"])
            gana += d > 1e-9
            pierde += d < -1e-9
            empata += abs(d) <= 1e-9
        filas.append([B, gana, empata, pierde] if gana + empata + pierde
                     else [B, "—", "—", "—"])
    partes.append(tabla(["B", "gana Halving", "empate", "gana uniforme"], filas))

    partes.append("\n## T8. Ablación de la poda (M = 3840, n = 150, B = M·n)\n")
    filas = []
    for escenario in ("una_regla", "multiples_reglas", "peor_caso"):
        for a in ("fuerza_bruta", "bt_solo_ramas", "bt_solo_hojas", "bt_ambas"):
            g = grupo(poda, escenario=escenario, algoritmo=a)
            filas.append([escenario, a, len(g), num(media(g, "consultas_nuevas"), 0),
                          num(media(g, "consultas_nuevas", 100 / 576000), 1),
                          num(media(g, "nodos_visitados"), 0),
                          num(media(g, "ramas_podadas"), 0),
                          num(media(g, "hojas_cortadas"), 0),
                          num(media(g, "cotas_calculadas"), 0),
                          num(media(g, "comprobaciones_cota"), 0),
                          num(media(g, "t_total_s"), 3)])
    partes.append(tabla(["escenario", "variante", "casos", "consultas", "% de M·n", "nodos",
                         "ramas podadas", "hojas cortadas", "cotas", "comprobaciones",
                         "tiempo (s)"], filas))

    texto = "\n".join(partes)
    with open(f"{DATOS}/resumen.md", "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"{DATOS}/resumen.md escrito; {revisadas} filas pasaron los controles")


if __name__ == "__main__":
    main()
