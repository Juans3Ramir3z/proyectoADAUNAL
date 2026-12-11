import unittest

from src.configuraciones import generar
from src.evaluador import Evaluador
from src.instancias import generar_caso
from src.reparto_uniforme import reparto_uniforme
from src.resultado import NO_CERTIFICADO, SIN_SOLUCION
from src.validacion import aciertos_completos


def correr(caso, B, **opciones):
    evaluador = Evaluador(caso, B)
    return reparto_uniforme(evaluador, **opciones), evaluador


def asignacion(evaluador, caso):
    return [evaluador.consultas_de(c) for c in generar(caso.tamanos)]


class PruebasUniforme(unittest.TestCase):
    def setUp(self):
        self.caso = generar_caso(1, n=10, tamanos=(2, 2))  # M = 4

    def test_reparte_el_residuo_de_a_una(self):
        r, evaluador = correr(self.caso, B=10)
        self.assertEqual(sorted(asignacion(evaluador, self.caso)), [2, 2, 3, 3])
        self.assertEqual(r.consultas_nuevas, 10)

    def test_el_residuo_es_reproducible(self):
        _, a = correr(self.caso, B=10, semilla=5)
        _, b = correr(self.caso, B=10, semilla=5)
        self.assertEqual(asignacion(a, self.caso), asignacion(b, self.caso))

    def test_presupuesto_menor_que_M(self):
        r, evaluador = correr(self.caso, B=3)
        self.assertEqual(sorted(asignacion(evaluador, self.caso)), [0, 1, 1, 1])
        self.assertEqual(evaluador.consultas_de(r.configuracion), 1)
        self.assertEqual(r.muestra, 1)

    def test_presupuesto_cero_no_declara_ganadora(self):
        r, _ = correr(self.caso, B=0)
        self.assertIsNone(r.configuracion)
        self.assertEqual(r.estado, SIN_SOLUCION)

    def test_no_pasa_de_n_por_configuracion(self):
        r, evaluador = correr(self.caso, B=1000)
        self.assertEqual(asignacion(evaluador, self.caso), [10, 10, 10, 10])
        self.assertEqual((r.consultas_nuevas, r.presupuesto_restante), (40, 960))
        mejor = max(aciertos_completos(self.caso, c) for c in generar(self.caso.tamanos))
        self.assertEqual((r.aciertos, r.muestra), (mejor, 10))
        self.assertEqual(r.estado, NO_CERTIFICADO)

    def test_nunca_excede_y_consume_lo_posible(self):
        for B in range(0, 45):
            r, evaluador = correr(self.caso, B=B)
            self.assertEqual(evaluador.consultas_nuevas, min(B, 40))
            cuotas = asignacion(evaluador, self.caso)
            self.assertLessEqual(max(cuotas) - min(cuotas), 1)

    def test_la_estimacion_corresponde_a_consultas_pagadas(self):
        for B in (3, 10, 17):
            r, evaluador = correr(self.caso, B=B)
            self.assertEqual(evaluador.consultas_de(r.configuracion), r.muestra)
            self.assertLessEqual(r.aciertos, r.muestra)


if __name__ == "__main__":
    unittest.main()
