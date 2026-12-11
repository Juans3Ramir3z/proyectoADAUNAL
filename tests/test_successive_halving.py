import unittest

from src.evaluador import Evaluador
from src.instancias import Caso, cargar_caso, generar_caso
from src.resultado import NO_CERTIFICADO, SIN_SOLUCION
from src.successive_halving import successive_halving
from src.validacion import aciertos_completos


def correr(caso, B=None, **opciones):
    evaluador = Evaluador(caso, caso.M * caso.n if B is None else B)
    return successive_halving(evaluador, **opciones), evaluador


def calendario(r):
    """[(candidatos, muestra, consultas nuevas), ...]"""
    return [(h["candidatos"], h["muestra"], h["consultas"]) for h in r.historial]


class PruebasHalving(unittest.TestCase):
    def test_31380_consultas_exactas(self):
        r, _ = correr(generar_caso(semilla=1, n=150), n0=2)
        self.assertEqual(r.consultas_nuevas, 31380)
        self.assertEqual(r.consultas_reutilizadas, 0)
        self.assertEqual(calendario(r), [
            (3840, 2, 7680), (1920, 4, 3840), (960, 8, 3840), (480, 16, 3840),
            (240, 32, 3840), (120, 64, 3840), (60, 128, 3840), (30, 150, 660)])
        self.assertEqual(r.muestra, 150)
        self.assertEqual(r.motivo_fin, "muestra completa")
        # Todos los finalistas se vieron completos, pero eso NO certifica
        self.assertEqual(r.estado, NO_CERTIFICADO)

    def test_cantidad_impar_de_candidatos_conserva_el_techo(self):
        caso = generar_caso(1, n=16, tamanos=(5,))
        r, _ = correr(caso, n0=2)
        self.assertEqual(calendario(r), [(5, 2, 10), (3, 4, 6), (2, 8, 8)])

    def test_cantidad_par_potencia_de_dos(self):
        caso = generar_caso(1, n=100, tamanos=(2, 2, 2))
        r, _ = correr(caso, n0=1)
        self.assertEqual(calendario(r), [(8, 1, 8), (4, 2, 4), (2, 4, 4)])

    def test_una_sola_configuracion_recibe_evidencia(self):
        caso = generar_caso(1, n=10, tamanos=(1, 1))
        r, _ = correr(caso, n0=2)
        self.assertEqual(r.configuracion, (0, 0))
        self.assertEqual((r.consultas_nuevas, r.muestra), (2, 2))

    def test_n0_mayor_que_n_se_limita(self):
        caso = generar_caso(1, n=3, tamanos=(2, 2))
        r, _ = correr(caso, n0=10)
        self.assertEqual(calendario(r), [(4, 3, 12)])

    def test_presupuesto_cero(self):
        r, _ = correr(generar_caso(1, n=10, tamanos=(2, 2)), B=0)
        self.assertIsNone(r.configuracion)
        self.assertEqual(r.estado, SIN_SOLUCION)
        self.assertEqual(r.motivo_fin, "no iniciado")

    def test_no_alcanza_la_primera_ronda_y_no_gasta_nada(self):
        caso = generar_caso(1, n=10, tamanos=(2, 2, 2))
        r, _ = correr(caso, B=15, n0=2)  # la ronda 0 necesita 16
        self.assertEqual(r.estado, SIN_SOLUCION)
        self.assertEqual(r.consultas_nuevas, 0)

    def test_no_inicia_una_ronda_que_no_puede_completar(self):
        caso = generar_caso(1, n=100, tamanos=(2, 2, 2))
        r, evaluador = correr(caso, B=13, n0=1)  # 8 + 4 = 12; la tercera pide 4
        self.assertEqual(r.consultas_nuevas, 12)
        self.assertEqual(r.muestra, 2)
        self.assertEqual(r.motivo_fin, "presupuesto")
        self.assertEqual(r.estado, NO_CERTIFICADO)
        self.assertEqual(evaluador.consultas_de(r.configuracion), 2)

    def test_empate_gana_la_primera_en_orden_lexicografico(self):
        caso = Caso(("a",), ("x", "y"), ((1, 1), (1, 1, 1)), (1,) * 20)
        r, _ = correr(caso, n0=1)
        self.assertEqual(r.configuracion, (0, 0))

    def test_misma_semilla_mismo_resultado(self):
        caso = generar_caso(3, n=40, tamanos=(3, 4, 5))
        a, _ = correr(caso, semilla=7)
        b, _ = correr(caso, semilla=7)
        self.assertEqual((a.configuracion, a.aciertos), (b.configuracion, b.aciertos))

    def test_puede_eliminar_al_optimo(self):
        caso = cargar_caso("casos/eliminacion_prematura.json")
        r, evaluador = correr(caso, n0=2, semilla=None)  # orden original
        self.assertEqual(r.configuracion, (0,))
        self.assertEqual(aciertos_completos(caso, (0,)), 2)
        self.assertEqual(aciertos_completos(caso, (2,)), 6)   # el óptimo
        self.assertEqual(evaluador.consultas_de((2,)), 2)     # salió en la ronda 0

    def test_nunca_excede_el_presupuesto(self):
        caso = generar_caso(2, n=12, tamanos=(3, 5))
        for B in range(0, 200, 7):
            r, evaluador = correr(caso, B=B, n0=2)
            self.assertLessEqual(evaluador.consultas_nuevas, B)

    def test_la_estimacion_corresponde_a_consultas_pagadas(self):
        caso = generar_caso(2, n=50, tamanos=(3, 5))
        r, evaluador = correr(caso)
        self.assertEqual(evaluador.consultas_de(r.configuracion), r.muestra)

    def test_n0_invalido(self):
        with self.assertRaises(ValueError):
            correr(generar_caso(1, n=5, tamanos=(2,)), n0=0)


if __name__ == "__main__":
    unittest.main()
