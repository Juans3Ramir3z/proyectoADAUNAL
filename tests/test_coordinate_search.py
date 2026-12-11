import unittest
from itertools import product

from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador
from src.instancias import Caso, cargar_caso, generar_caso
from src.resultado import NO_CERTIFICADO, SIN_SOLUCION
from src.validacion import aciertos_completos

LOCAL = "casos/optimo_local.json"


def correr(caso, B=None, **opciones):
    evaluador = Evaluador(caso, caso.M * caso.n if B is None else B)
    return coordinate_search(evaluador, **opciones), evaluador


def optimo(caso):
    return max(aciertos_completos(caso, c)
               for c in product(*(range(k) for k in caso.tamanos)))


class PruebasCoordinate(unittest.TestCase):
    def test_converge_a_un_optimo_local_inferior_al_global(self):
        caso = cargar_caso(LOCAL)
        r, _ = correr(caso, inicial=(0, 0))
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 8))
        self.assertEqual(r.motivo_fin, "convergencia")
        self.assertEqual((r.pasadas, r.consultas_nuevas), (1, 30))
        self.assertEqual(optimo(caso), 10)
        self.assertEqual(r.estado, NO_CERTIFICADO)

    def test_trayectoria_y_reutilizacion_desde_otro_inicio(self):
        r, _ = correr(cargar_caso(LOCAL), inicial=(1, 0))
        self.assertEqual([(h["configuracion"], h["aciertos"]) for h in r.historial],
                         [((1, 0), 6), ((0, 0), 8)])
        self.assertEqual(r.pasadas, 2)
        # (1,0), (0,0), (0,1): la óptima (1,1) nunca es vecina de lo visitado
        self.assertEqual(r.consultas_nuevas, 30)
        self.assertEqual(r.consultas_reutilizadas, 20)  # pasada 2: todo en caché

    def test_desde_el_optimo_se_queda(self):
        r, _ = correr(cargar_caso(LOCAL), inicial=(1, 1))
        self.assertEqual((r.configuracion, r.aciertos), ((1, 1), 10))
        self.assertEqual(r.motivo_fin, "convergencia")

    def test_limite_de_pasadas(self):
        r, _ = correr(cargar_caso(LOCAL), inicial=(1, 0), max_pasadas=1)
        self.assertEqual(r.motivo_fin, "límite de pasadas")
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 8))

    def test_cero_pasadas_solo_evalua_el_inicio(self):
        r, _ = correr(cargar_caso(LOCAL), max_pasadas=0)
        self.assertEqual((r.consultas_nuevas, r.motivo_fin), (10, "límite de pasadas"))

    def test_presupuesto_cero_o_insuficiente_para_el_inicio(self):
        for B in (0, 9):
            r, _ = correr(cargar_caso(LOCAL), B=B)
            self.assertIsNone(r.configuracion)
            self.assertEqual(r.estado, SIN_SOLUCION)
            self.assertEqual(r.motivo_fin, "sin evaluación inicial")

    def test_interrupcion_por_presupuesto_no_es_convergencia(self):
        r, _ = correr(cargar_caso(LOCAL), B=15)
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 8))
        self.assertEqual(r.motivo_fin, "presupuesto")

    def test_conserva_una_mejora_completa_antes_de_agotarse(self):
        r, _ = correr(cargar_caso(LOCAL), B=20, inicial=(1, 0))
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 8))
        self.assertEqual(r.motivo_fin, "presupuesto")

    def test_con_presupuesto_justo_converge(self):
        r, _ = correr(cargar_caso(LOCAL), B=30)
        self.assertEqual(r.motivo_fin, "convergencia")

    def test_los_empates_no_mueven(self):
        caso = Caso(("a",), ("x", "y"), ((1, 1), (1, 1)), (1, 1))
        r, _ = correr(caso, inicial=(1, 1))
        self.assertEqual(r.configuracion, (1, 1))

    def test_muestra_parcial(self):
        caso = generar_caso(1, n=40, tamanos=(3, 3, 3))
        r, evaluador = correr(caso, n0=8)
        self.assertEqual(r.muestra, 8)
        self.assertEqual(evaluador.consultas_de(r.configuracion), 8)

    def test_cota_de_consultas(self):
        for semilla in range(20):
            caso = generar_caso(semilla, n=15, tamanos=(3, 4, 2, 3))
            for L in (1, 2, 5):
                r, evaluador = correr(caso, n0=10, max_pasadas=L)
                maximo = 10 * (1 + L * sum(k - 1 for k in caso.tamanos))
                self.assertLessEqual(evaluador.solicitudes, maximo)
                self.assertLessEqual(r.consultas_nuevas, min(maximo, caso.M * 10))

    def test_cada_paso_mejora_estrictamente(self):
        for semilla in range(20):
            r, _ = correr(generar_caso(semilla, n=30, tamanos=(4, 4, 4, 4)))
            puntajes = [h["aciertos"] for h in r.historial]
            self.assertEqual(puntajes, sorted(set(puntajes)))

    def test_parametros_invalidos(self):
        caso = cargar_caso(LOCAL)
        for malos in ({"inicial": (5, 0)}, {"n0": 0}, {"n0": 11}, {"max_pasadas": -1}):
            with self.assertRaises(ValueError, msg=malos):
                correr(caso, **malos)


if __name__ == "__main__":
    unittest.main()
