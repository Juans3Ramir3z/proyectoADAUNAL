import unittest

from src.configuraciones import generar
from src.evaluador import (
    Evaluador,
    PresupuestoAgotado,
    cobertura,
    evaluar,
)
from src.instancias import Caso, cargar_caso, generar_caso
from src.validacion import aciertos_completos

MANUAL = "casos/ejemplo_manual.json"
LOCAL = "casos/optimo_local.json"


class PruebasEvaluacion(unittest.TestCase):
    def setUp(self):
        self.caso = cargar_caso(MANUAL)

    def test_cobertura_es_la_union(self):
        # json_valido = bit 0, una_palabra = bit 1, longitud_maxima = bit 2
        self.assertEqual(cobertura(self.caso, (0, 0)), 0b011)
        self.assertEqual(cobertura(self.caso, (1, 1)), 0b100)

    def test_resultados_del_ejemplo_manual(self):
        resultados = [evaluar(self.caso, (0, 0), t) for t in range(4)]
        self.assertEqual(resultados, [1, 1, 1, 0])

    def test_aciertos_de_las_cuatro_configuraciones(self):
        aciertos = [aciertos_completos(self.caso, c) for c in generar((2, 2))]
        self.assertEqual(aciertos, [3, 2, 2, 1])

    def test_con_varias_reglas_se_exigen_todas(self):
        caso = Caso(("a", "b"), ("x", "y"), ((0b01,), (0b00, 0b10)), (0b11,))
        self.assertEqual(evaluar(caso, (0, 0), 0), 0)  # solo cubre "a"
        self.assertEqual(evaluar(caso, (0, 1), 0), 1)  # cubre "a" y "b"

    def test_precision_cero_y_precision_uno(self):
        caso = Caso(("a",), ("x",), ((0, 1),), (1, 1, 1))
        self.assertEqual(aciertos_completos(caso, (0,)), 0)
        self.assertEqual(aciertos_completos(caso, (1,)), 3)

    def test_contraejemplo_de_optimo_local_80_60_70_100(self):
        caso = cargar_caso(LOCAL)
        esperado = {(0, 0): 8, (1, 0): 6, (0, 1): 7, (1, 1): 10}
        for config, aciertos in esperado.items():
            self.assertEqual(aciertos_completos(caso, config), aciertos, msg=config)


class PruebasPresupuesto(unittest.TestCase):
    def setUp(self):
        self.caso = cargar_caso(MANUAL)

    def test_devuelve_lo_mismo_que_la_evaluacion_directa(self):
        ev = Evaluador(self.caso, presupuesto=4)
        self.assertEqual([ev.evaluar((0, 0), t) for t in range(4)], [1, 1, 1, 0])

    def test_cada_consulta_nueva_descuenta_una(self):
        ev = Evaluador(self.caso, presupuesto=10)
        ev.evaluar((0, 0), 0)
        ev.evaluar((0, 0), 1)
        ev.evaluar((1, 0), 0)
        self.assertEqual(ev.consultas_nuevas, 3)
        self.assertEqual(ev.restante, 7)
        self.assertEqual(ev.consultas_de((0, 0)), 2)
        self.assertEqual(ev.consultas_de((1, 0)), 1)
        self.assertEqual(ev.consultas_de((1, 1)), 0)

    def test_repetir_consulta_usa_la_cache_y_no_cobra(self):
        ev = Evaluador(self.caso, presupuesto=10)
        primera = ev.evaluar((0, 0), 0)
        segunda = ev.evaluar((0, 0), 0)
        self.assertEqual(primera, segunda)
        self.assertEqual(ev.consultas_nuevas, 1)
        self.assertEqual(ev.aciertos_cache, 1)
        self.assertEqual(ev.solicitudes, 2)

    def test_presupuesto_cero(self):
        ev = Evaluador(self.caso, presupuesto=0)
        with self.assertRaises(PresupuestoAgotado):
            ev.evaluar((0, 0), 0)
        self.assertEqual(ev.consultas_nuevas, 0)
        self.assertEqual(ev.solicitudes, 0)

    def test_nunca_se_excede_el_presupuesto(self):
        ev = Evaluador(self.caso, presupuesto=3)
        for t in range(3):
            ev.evaluar((0, 0), t)
        for _ in range(5):
            with self.assertRaises(PresupuestoAgotado):
                ev.evaluar((0, 0), 3)
        self.assertEqual(ev.consultas_nuevas, 3)
        self.assertEqual(ev.restante, 0)

    def test_con_presupuesto_agotado_la_cache_sigue_disponible(self):
        ev = Evaluador(self.caso, presupuesto=1)
        ev.evaluar((0, 0), 0)
        self.assertEqual(ev.evaluar((0, 0), 0), 1)

    def test_presupuesto_menor_que_el_numero_de_configuraciones(self):
        caso = generar_caso(semilla=1, n=10)
        ev = Evaluador(caso, presupuesto=100)
        with self.assertRaises(PresupuestoAgotado):
            for config in generar(caso.tamanos):
                ev.evaluar(config, 0)
        self.assertEqual(ev.consultas_nuevas, 100)

    def test_presupuesto_exhaustivo_alcanza_exactamente(self):
        caso = generar_caso(semilla=1, n=5, tamanos=(2, 3))
        ev = Evaluador(caso, presupuesto=caso.M * caso.n)
        for config in generar(caso.tamanos):
            for t in range(caso.n):
                ev.evaluar(config, t)
        self.assertEqual(ev.consultas_nuevas, 30)
        self.assertEqual(ev.restante, 0)

    def test_cada_evaluador_empieza_de_cero(self):
        primero = Evaluador(self.caso, presupuesto=5)
        primero.evaluar((0, 0), 0)
        segundo = Evaluador(self.caso, presupuesto=5)
        self.assertEqual(segundo.consultas_nuevas, 0)
        self.assertEqual(segundo.aciertos_cache, 0)

    def test_presupuesto_invalido(self):
        for malo in (-1, 2.5):
            with self.assertRaises(ValueError, msg=malo):
                Evaluador(self.caso, presupuesto=malo)

    def test_consulta_invalida_no_cobra(self):
        ev = Evaluador(self.caso, presupuesto=5)
        for config, t in [((2, 0), 0), ((0,), 0), ((0, 0), 4), ((0, 0), -1)]:
            with self.assertRaises(ValueError, msg=(config, t)):
                ev.evaluar(config, t)
        self.assertEqual(ev.consultas_nuevas, 0)

    def test_acepta_lista_o_tupla_como_la_misma_configuracion(self):
        ev = Evaluador(self.caso, presupuesto=5)
        ev.evaluar((0, 0), 0)
        ev.evaluar([0, 0], 0)
        self.assertEqual(ev.consultas_nuevas, 1)


if __name__ == "__main__":
    unittest.main()
