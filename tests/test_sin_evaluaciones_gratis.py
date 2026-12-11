"""Comprueba que los algoritmos de búsqueda solo aprenden pagando consultas."""

import ast
import unittest
from unittest import mock

import src.evaluador
from src.backtracking import backtracking
from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador
from src.fuerza_bruta import fuerza_bruta
from src.instancias import generar_caso
from src.reparto_uniforme import reparto_uniforme
from src.successive_halving import successive_halving

ALGORITMOS = ["src/fuerza_bruta.py", "src/backtracking.py",
              "src/successive_halving.py", "src/coordinate_search.py",
              "src/reparto_uniforme.py", "src/muestreo.py"]


class PruebasSinEvaluacionesGratis(unittest.TestCase):
    def test_los_algoritmos_no_importan_la_validacion_ni_la_evaluacion_directa(self):
        permitido_del_evaluador = {"PresupuestoAgotado"}
        for ruta in ALGORITMOS:
            with open(ruta, encoding="utf-8") as archivo:
                arbol = ast.parse(archivo.read())
            for nodo in ast.walk(arbol):
                if isinstance(nodo, ast.Import):
                    for alias in nodo.names:
                        self.assertFalse(alias.name.startswith("src"), (ruta, alias.name))
                if isinstance(nodo, ast.ImportFrom):
                    self.assertNotEqual(nodo.module, "src.validacion", ruta)
                    self.assertNotEqual(nodo.module, "src", ruta)
                    if nodo.module == "src.evaluador":
                        nombres = {a.name for a in nodo.names}
                        self.assertLessEqual(nombres, permitido_del_evaluador, ruta)
                if isinstance(nodo, ast.Attribute):
                    self.assertNotIn(nodo.attr, ("_caso", "_cache"), ruta)

    def test_cada_evaluacion_real_fue_cobrada(self):
        caso = generar_caso(semilla=2, n=10, tamanos=(3, 3, 3))
        algoritmos = [
            lambda ev: fuerza_bruta(ev),
            lambda ev: backtracking(ev, caso.cobertura, caso.instancias),
        ]
        for algoritmo in algoritmos:
            evaluador = Evaluador(caso, caso.M * caso.n)
            with mock.patch.object(src.evaluador, "evaluar", wraps=src.evaluador.evaluar) as espia:
                resultado = algoritmo(evaluador)
            self.assertEqual(espia.call_count, resultado.consultas_nuevas)
            self.assertEqual(espia.call_count, evaluador.consultas_nuevas)

    def test_los_heuristicos_pagan_cada_evaluacion_y_no_comparten_cache(self):
        caso = generar_caso(semilla=2, n=20, tamanos=(3, 3, 3))
        for algoritmo in (successive_halving, coordinate_search, reparto_uniforme):
            consumos = []
            for _ in range(2):  # dos evaluadores nuevos: mismo consumo
                evaluador = Evaluador(caso, 200)
                with mock.patch.object(src.evaluador, "evaluar",
                                       wraps=src.evaluador.evaluar) as espia, \
                     mock.patch("src.validacion.aciertos_completos",
                                side_effect=AssertionError("evaluación gratis")):
                    resultado = algoritmo(evaluador)
                self.assertEqual(espia.call_count, resultado.consultas_nuevas)
                self.assertLessEqual(resultado.consultas_nuevas, 200)
                consumos.append(resultado.consultas_nuevas)
            self.assertEqual(consumos[0], consumos[1])
            self.assertGreater(consumos[0], 0)

    def test_la_ganadora_fue_evaluada_en_todas_las_instancias(self):
        for semilla in range(10):
            caso = generar_caso(semilla, n=10, tamanos=(3, 3, 3))
            evaluador = Evaluador(caso, caso.M * caso.n)
            r = backtracking(evaluador, caso.cobertura, caso.instancias)
            self.assertEqual(evaluador.consultas_de(r.configuracion), caso.n)


if __name__ == "__main__":
    unittest.main()
