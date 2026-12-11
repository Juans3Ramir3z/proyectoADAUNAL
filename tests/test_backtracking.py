import unittest
from itertools import product

from src.backtracking import backtracking, cota_superior, uniones_restantes
from src.evaluador import Evaluador, cobertura
from src.fuerza_bruta import fuerza_bruta
from src.instancias import Caso, cargar_caso, generar_caso
from src.resultado import NO_CERTIFICADO, OPTIMO_CERTIFICADO, SIN_SOLUCION
from src.validacion import aciertos_completos

MANUAL = "casos/ejemplo_manual.json"
ESCENARIOS = [(1, 1), (2, 3)]


def correr(caso, presupuesto=None, **opciones):
    if presupuesto is None:
        presupuesto = caso.M * caso.n
    evaluador = Evaluador(caso, presupuesto)
    return backtracking(evaluador, caso.cobertura, caso.instancias, **opciones)


def caso_sin_poda(tamanos, n):
    """Peor caso: la cota siempre promete n aciertos y nadie logra ninguno.

    La instancia exige las reglas a y b; solo la ÚLTIMA categoría las ofrece,
    pero en opciones distintas, así que ninguna configuración tiene las dos.
    """
    *primeras, ultima = tamanos
    cobertura_ultima = tuple(0b01 if o % 2 == 0 else 0b10 for o in range(ultima))
    tabla = tuple((0,) * k for k in primeras) + (cobertura_ultima,)
    nombres = tuple(f"c{i}" for i in range(len(tamanos)))
    return Caso(("a", "b"), nombres, tabla, (0b11,) * n)


class PruebasCota(unittest.TestCase):
    def test_uniones_restantes(self):
        tabla = ((0b0001, 0b0010), (0b0100,), (0b1000, 0b0001))
        self.assertEqual(uniones_restantes(tabla), [0b1111, 0b1101, 0b1001, 0])

    def test_cota_cuenta_instancias_contenidas(self):
        self.assertEqual(cota_superior(0b011, (0b001, 0b011, 0b100, 0b111)), 2)

    def test_la_cota_domina_a_todos_los_descendientes(self):
        for semilla in range(8):
            for escenario in ESCENARIOS:
                caso = generar_caso(semilla, n=20, tamanos=(3, 2, 3, 2),
                                    reglas_por_instancia=escenario)
                resto = uniones_restantes(caso.cobertura)
                d = len(caso.tamanos)
                for nivel in range(d + 1):
                    for prefijo in product(*(range(k) for k in caso.tamanos[:nivel])):
                        posibles = resto[nivel]
                        for i, opcion in enumerate(prefijo):
                            posibles |= caso.cobertura[i][opcion]
                        cota = cota_superior(posibles, caso.instancias)
                        for cola in product(*(range(k) for k in caso.tamanos[nivel:])):
                            hoja = prefijo + cola
                            # lema: la cobertura del descendiente está contenida
                            self.assertEqual(cobertura(caso, hoja) & ~posibles, 0)
                            self.assertLessEqual(aciertos_completos(caso, hoja), cota)


class PruebasEquivalencia(unittest.TestCase):
    def test_ejemplo_manual_optimo_3_de_4(self):
        r = correr(cargar_caso(MANUAL))
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 3))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_mismo_resultado_que_fuerza_bruta_en_casos_aleatorios(self):
        for semilla in range(40):
            for escenario in ESCENARIOS:
                for poda_hojas in (True, False):
                    caso = generar_caso(semilla, n=15, tamanos=(3, 3, 2, 3),
                                        reglas_por_instancia=escenario)
                    fb = fuerza_bruta(Evaluador(caso, caso.M * caso.n))
                    bt = correr(caso, poda_hojas=poda_hojas)
                    contexto = (semilla, escenario, poda_hojas)
                    self.assertEqual(bt.aciertos, fb.aciertos, contexto)
                    self.assertEqual(bt.configuracion, fb.configuracion, contexto)
                    self.assertEqual(bt.estado, OPTIMO_CERTIFICADO, contexto)
                    self.assertLessEqual(bt.consultas_nuevas, fb.consultas_nuevas, contexto)

    def test_una_sola_configuracion(self):
        caso = Caso(("a",), ("x",), ((1,),), (1, 1))
        r = correr(caso)
        self.assertEqual((r.configuracion, r.aciertos), ((0,), 2))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_todas_empatadas(self):
        caso = Caso(("a",), ("x", "y"), ((1, 1), (1, 1)), (1, 1, 1))
        r = correr(caso)
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 3))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_todas_con_precision_cero(self):
        caso = Caso(("a",), ("x", "y"), ((0, 0), (0, 0)), (1, 1, 1))
        r = correr(caso)
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 0))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)

    def test_existe_una_configuracion_perfecta(self):
        caso = Caso(("a", "b"), ("x", "y"), ((0, 1), (0, 2)), (1, 2, 3))
        r = correr(caso)
        self.assertEqual((r.configuracion, r.aciertos), ((1, 1), 3))
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)


class PruebasPresupuesto(unittest.TestCase):
    def test_presupuesto_cero(self):
        r = correr(cargar_caso(MANUAL), presupuesto=0)
        self.assertIsNone(r.configuracion)
        self.assertEqual(r.estado, SIN_SOLUCION)
        self.assertEqual(r.consultas_nuevas, 0)

    def test_no_alcanza_para_una_configuracion_completa(self):
        r = correr(cargar_caso(MANUAL), presupuesto=3)
        self.assertEqual(r.estado, SIN_SOLUCION)
        self.assertIsNone(r.aciertos)

    def test_agotado_durante_la_busqueda_no_certifica(self):
        r = correr(cargar_caso(MANUAL), presupuesto=5)
        self.assertEqual((r.configuracion, r.aciertos), ((0, 0), 3))
        self.assertEqual(r.estado, NO_CERTIFICADO)

    def test_certifica_si_el_presupuesto_alcanza_justo(self):
        # El ejemplo manual necesita 7 consultas con poda (16 sin ella).
        r = correr(cargar_caso(MANUAL), presupuesto=7)
        self.assertEqual(r.estado, OPTIMO_CERTIFICADO)
        self.assertEqual(r.presupuesto_restante, 0)
        self.assertEqual(correr(cargar_caso(MANUAL), presupuesto=6).estado, NO_CERTIFICADO)

    def test_con_cualquier_presupuesto_nunca_miente(self):
        caso = generar_caso(semilla=3, n=6, tamanos=(2, 3, 2))
        optimo = max(aciertos_completos(caso, c) for c in product(range(2), range(3), range(2)))
        for B in range(caso.M * caso.n + 1):
            r = correr(caso, presupuesto=B)
            self.assertLessEqual(r.consultas_nuevas, B)
            if r.configuracion is not None:
                self.assertEqual(r.aciertos, aciertos_completos(caso, r.configuracion))
            if r.estado == OPTIMO_CERTIFICADO:
                self.assertEqual(r.aciertos, optimo)


class PruebasContadores(unittest.TestCase):
    def test_ejemplo_manual_paso_a_paso(self):
        r = correr(cargar_caso(MANUAL))
        self.assertEqual(r.nodos_visitados, 5)
        self.assertEqual(r.nodos_expandidos, 2)
        self.assertEqual(r.ramas_podadas, 1)
        self.assertEqual(r.hojas_visitadas, 2)
        self.assertEqual(r.configuraciones_completas, 1)
        self.assertEqual(r.hojas_cortadas, 1)
        self.assertEqual(r.configuraciones_podadas, 2)
        self.assertEqual(r.consultas_nuevas, 7)
        self.assertEqual(r.consultas_reutilizadas, 0)
        self.assertEqual(r.cotas_calculadas, 1)
        self.assertEqual(r.comprobaciones_cota, 4)

    def test_peor_caso_recorre_los_4309_nodos(self):
        caso = caso_sin_poda((4, 4, 4, 6, 10), n=2)
        r = correr(caso)
        self.assertEqual(r.nodos_visitados, 4309)
        self.assertEqual(r.nodos_expandidos, 469)
        self.assertEqual(r.hojas_visitadas, 3840)
        self.assertEqual(r.ramas_podadas, 0)
        self.assertEqual(r.configuraciones_completas, 3840)
        self.assertEqual(r.consultas_nuevas, 3840 * 2)
        # La raíz y los primeros nodos no calculan cota: aún no hay incumbente.
        self.assertEqual(r.cotas_calculadas, 469 - 5)
        self.assertEqual(r.comprobaciones_cota, (469 - 5) * 2)

    def test_identidades_entre_contadores(self):
        for semilla in range(10):
            caso = generar_caso(semilla, n=12, tamanos=(3, 4, 2, 3))
            r = correr(caso)
            self.assertEqual(r.nodos_visitados,
                             r.nodos_expandidos + r.ramas_podadas + r.hojas_visitadas)
            self.assertEqual(r.hojas_visitadas,
                             r.configuraciones_completas + r.hojas_cortadas)
            self.assertEqual(r.hojas_visitadas + r.configuraciones_podadas, caso.M)
            self.assertEqual(r.comprobaciones_cota, r.cotas_calculadas * caso.n)


class PruebasEntrada(unittest.TestCase):
    def test_estructura_que_no_corresponde_al_evaluador(self):
        caso = cargar_caso(MANUAL)
        with self.assertRaises(ValueError):
            backtracking(Evaluador(caso, 5), caso.cobertura, caso.instancias[:2])


if __name__ == "__main__":
    unittest.main()
