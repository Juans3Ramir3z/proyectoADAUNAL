"""Fase 4: vacíos que faltaban por cubrir."""

import unittest
from math import ceil
from unittest import mock

import src.backtracking
from src.backtracking import backtracking
from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador
from src.fuerza_bruta import fuerza_bruta
from src.instancias import (cargar_caso, generar_caso, generar_caso_satisfacible,
                            generar_peor_caso)
from src.reparto_uniforme import reparto_uniforme
from src.successive_halving import successive_halving
from src.validacion import aciertos_completos
from tests.test_main import ejecutar

CASOS = ["ejemplo_manual", "eliminacion_prematura", "garantia_ajustada", "optimo_local",
         "una_regla_s1", "multiples_reglas_s1", "satisfacibles_s1", "peor_caso"]


def techo_log2(x):
    """Menor e >= 0 con 2^e >= x (sin decimales)."""
    e = 0
    while 2 ** e < x:
        e += 1
    return e


class PruebasFormulasHalving(unittest.TestCase):
    def calendario(self, M, n, n0):
        """Calendario teórico, escrito aparte del algoritmo."""
        n0 = min(n0, n)
        candidatos, vistas, r, filas = M, 0, 0, []
        while True:
            muestra = min(n0 * 2 ** r, n)
            filas.append((candidatos, muestra, candidatos * (muestra - vistas)))
            vistas = muestra
            candidatos = ceil(candidatos / 2)
            if muestra == n or candidatos == 1:
                return filas
            r += 1

    def test_el_codigo_sigue_el_calendario_en_muchos_parametros(self):
        for M in (1, 2, 3, 5, 8, 17, 33):
            for n in (1, 2, 7, 16, 40):
                for n0 in (1, 2, 3, 50):
                    caso = generar_caso(1, n, tamanos=(M,))
                    r = successive_halving(Evaluador(caso, M * n), n0=n0)
                    real = [(h["candidatos"], h["muestra"], h["consultas"])
                            for h in r.historial]
                    self.assertEqual(real, self.calendario(M, n, n0), (M, n, n0))

    def test_formula_del_numero_de_rondas_y_cota_de_consultas(self):
        for M in range(1, 300):
            for n in (1, 2, 3, 7, 16, 150, 1000):
                for n0 in (1, 2, 3, 5, 64, 2000):
                    filas = self.calendario(M, n, n0)
                    R, Q = len(filas), sum(f[2] for f in filas)
                    m0 = min(n0, n)
                    if M >= 2:
                        esperado = min(techo_log2(M),
                                       techo_log2(ceil(n / m0)) + 1)
                    else:
                        esperado = 1
                    self.assertEqual(R, esperado, (M, n, n0))
                    self.assertLessEqual(Q, M * n, (M, n, n0))
                    self.assertLess(2 * Q, m0 * M * (R + 3), (M, n, n0))

    def test_caso_principal_ocho_rondas(self):
        filas = self.calendario(3840, 150, 2)
        self.assertEqual((len(filas), sum(f[2] for f in filas)), (8, 31380))


class PruebasVariantesDeBacktracking(unittest.TestCase):
    def test_las_cuatro_combinaciones_de_poda_dan_el_mismo_optimo(self):
        for semilla in range(15):
            caso = generar_caso(semilla, n=15, tamanos=(3, 3, 2, 3))
            fb = fuerza_bruta(Evaluador(caso, caso.M * caso.n))
            for ramas in (True, False):
                for hojas in (True, False):
                    r = backtracking(Evaluador(caso, caso.M * caso.n), caso.cobertura,
                                     caso.instancias, poda_ramas=ramas, poda_hojas=hojas)
                    self.assertEqual((r.configuracion, r.aciertos, r.estado),
                                     (fb.configuracion, fb.aciertos, fb.estado))
                    if not ramas:
                        self.assertEqual((r.cotas_calculadas, r.ramas_podadas), (0, 0))
                    if not hojas:
                        self.assertEqual(r.hojas_cortadas, 0)
                    if not ramas and not hojas:
                        self.assertEqual(r.consultas_nuevas, caso.M * caso.n)

    def test_el_contador_de_cotas_coincide_con_las_llamadas_reales(self):
        caso = generar_caso(3, n=20, tamanos=(3, 4, 3))
        original = src.backtracking.cota_superior
        with mock.patch.object(src.backtracking, "cota_superior", wraps=original) as espia:
            r = backtracking(Evaluador(caso, caso.M * caso.n), caso.cobertura, caso.instancias)
        self.assertEqual(espia.call_count, r.cotas_calculadas)
        self.assertEqual(r.comprobaciones_cota, espia.call_count * caso.n)


class PruebasPeorCaso(unittest.TestCase):
    def test_no_permite_ninguna_poda_en_distintos_tamanos(self):
        for tamanos in [(2, 2, 2, 2, 2), (2, 2, 3, 3, 4), (4, 4, 4, 4, 4)]:
            for n in (1, 7):
                caso = generar_peor_caso(tamanos, n)
                r = backtracking(Evaluador(caso, caso.M * n), caso.cobertura, caso.instancias)
                self.assertEqual((r.ramas_podadas, r.hojas_cortadas), (0, 0))
                self.assertEqual(r.consultas_nuevas, caso.M * n)

    def test_coincide_con_el_archivo(self):
        self.assertEqual(generar_peor_caso((4, 4, 4, 6, 10), 150),
                         cargar_caso("casos/peor_caso.json"))

    def test_la_ultima_categoria_necesita_dos_opciones(self):
        with self.assertRaises(ValueError):
            generar_peor_caso((3, 1), 5)


class PruebasReproducibilidad(unittest.TestCase):
    def test_los_archivos_se_regeneran_identicos(self):
        self.assertEqual(generar_caso(1, 150), cargar_caso("casos/una_regla_s1.json"))
        self.assertEqual(generar_caso(1, 150, reglas_por_instancia=(2, 3)),
                         cargar_caso("casos/multiples_reglas_s1.json"))
        self.assertEqual(generar_caso_satisfacible(1, 150),
                         cargar_caso("casos/satisfacibles_s1.json"))


class PruebasIntegracion(unittest.TestCase):
    def test_los_algoritmos_en_todos_los_casos_con_poco_presupuesto(self):
        for nombre in CASOS:
            caso = cargar_caso(f"casos/{nombre}.json")
            B = min(caso.M * caso.n, 9000)
            algoritmos = [
                fuerza_bruta,
                lambda ev: backtracking(ev, caso.cobertura, caso.instancias),
                successive_halving, coordinate_search, reparto_uniforme,
            ]
            for algoritmo in algoritmos:
                evaluador = Evaluador(caso, B)
                r = algoritmo(evaluador)
                self.assertLessEqual(r.consultas_nuevas, B, nombre)
                self.assertEqual(r.consultas_nuevas, evaluador.consultas_nuevas)
                if r.configuracion is None:
                    self.assertIsNone(r.aciertos)
                elif r.muestra in (None, caso.n):
                    self.assertEqual(r.aciertos, aciertos_completos(caso, r.configuracion),
                                     (nombre, r.algoritmo))

    def test_json_mal_formado_da_un_mensaje_claro(self):
        r = ejecutar("--caso", "README.md", "--algoritmo", "halving")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Error:", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
