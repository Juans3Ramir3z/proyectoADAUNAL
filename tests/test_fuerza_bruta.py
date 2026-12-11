import unittest

from src.evaluador import Evaluador
from src.fuerza_bruta import fuerza_bruta
from src.instancias import Caso, cargar_caso, generar_caso
from src.resultado import NO_CERTIFICADO, OPTIMO_CERTIFICADO, SIN_SOLUCION

MANUAL = "casos/ejemplo_manual.json"


def correr(caso, presupuesto=None):
    if presupuesto is None:
        presupuesto = caso.M * caso.n
    return fuerza_bruta(Evaluador(caso, presupuesto))


class PruebasFuerzaBruta(unittest.TestCase):
    def test_ejemplo_manual_optimo_3_de_4(self):
        r = correr(cargar_caso(MANUAL))
        self.assertEqual(r.configuracion, (0, 0))
        self.assertEqual(r.aciertos, 3)
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_ejecucion_completa_usa_exactamente_M_por_n(self):
        caso = generar_caso(semilla=1, n=7, tamanos=(2, 3, 4))
        r = correr(caso)
        self.assertEqual(r.consultas_nuevas, 24 * 7)
        self.assertEqual(r.consultas_reutilizadas, 0)
        self.assertEqual(r.configuraciones_completas, 24)
        self.assertEqual(r.presupuesto_restante, 0)

    def test_una_sola_configuracion(self):
        caso = Caso(("a",), ("x",), ((1,),), (1, 1))
        r = correr(caso)
        self.assertEqual((r.configuracion, r.aciertos), ((0,), 2))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_empate_gana_la_primera_en_orden_lexicografico(self):
        caso = Caso(("a",), ("x", "y"), ((1, 1), (1, 1)), (1,))
        self.assertEqual(correr(caso).configuracion, (0, 0))

    def test_presupuesto_cero_no_da_solucion(self):
        r = correr(cargar_caso(MANUAL), presupuesto=0)
        self.assertIsNone(r.configuracion)
        self.assertIsNone(r.aciertos)
        self.assertEqual(r.estado, SIN_SOLUCION)

    def test_no_alcanza_para_una_configuracion_completa(self):
        r = correr(cargar_caso(MANUAL), presupuesto=3)
        self.assertIsNone(r.configuracion)
        self.assertEqual(r.estado, SIN_SOLUCION)
        self.assertEqual(r.consultas_nuevas, 3)

    def test_presupuesto_agotado_a_mitad_no_certifica(self):
        r = correr(cargar_caso(MANUAL), presupuesto=10)  # 2 completas y media
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 3))
        self.assertEqual(r.configuraciones_completas, 2)
        self.assertEqual(r.consultas_nuevas, 10)
        self.assertEqual(r.estado, NO_CERTIFICADO)

    def test_una_evaluacion_parcial_nunca_es_incumbente(self):
        # La segunda configuración es la mejor, pero el presupuesto solo alcanza
        # para ver una parte: debe reportarse la primera.
        caso = Caso(("a", "b"), ("x",), ((0b01, 0b10),), (0b01, 0b10, 0b10, 0b10))
        r = correr(caso, presupuesto=7)
        self.assertEqual((r.configuracion, r.aciertos), ((0,), 1))
        self.assertEqual(r.estado, NO_CERTIFICADO)


if __name__ == "__main__":
    unittest.main()
