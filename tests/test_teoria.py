"""Comprobaciones de la garantía de 1/2, la no submodularidad y la reducción.

Las pruebas NO demuestran estos resultados (la demostración está en
el informe tecnico); solo detectan errores en casos pequeños.
"""

import random
import unittest
from itertools import combinations, product

from src.coordinate_search import coordinate_search
from src.evaluador import Evaluador
from src.instancias import Caso, cargar_caso, generar_caso
from src.reduccion import reducir
from src.validacion import aciertos_completos


def todas(caso):
    return product(*(range(k) for k in caso.tamanos))


def optimo(caso):
    return max(aciertos_completos(caso, c) for c in todas(caso))


class PruebasGarantiaUnMedio(unittest.TestCase):
    def test_todo_optimo_local_alcanza_la_mitad(self):
        for semilla in range(40):
            caso = generar_caso(semilla, n=20, tamanos=(3, 3, 3))  # una regla
            mejor = optimo(caso)
            for inicio in todas(caso):
                evaluador = Evaluador(caso, caso.M * caso.n)
                r = coordinate_search(evaluador, inicial=inicio, max_pasadas=100)
                self.assertEqual(r.motivo_fin, "convergencia")
                self.assertGreaterEqual(2 * r.aciertos, mejor, (semilla, inicio))

    def test_la_constante_un_medio_se_alcanza(self):
        caso = cargar_caso("casos/garantia_ajustada.json")
        r = coordinate_search(Evaluador(caso, 100), inicial=(0, 1))
        self.assertEqual((r.aciertos, r.motivo_fin), (1, "convergencia"))
        self.assertEqual(optimo(caso), 2)

    def test_con_dos_reglas_por_instancia_no_hay_submodularidad(self):
        # Una instancia que exige a y b. Opción 0 = nada.
        caso = Caso(("a", "b"), ("x", "y"), ((0, 0b01), (0, 0b10)), (0b11,))
        f = lambda c: aciertos_completos(caso, c)
        ganancia_de_b_sin_a = f((0, 1)) - f((0, 0))
        ganancia_de_b_con_a = f((1, 1)) - f((1, 0))
        # Submodular exigiría ganancia_con_a <= ganancia_sin_a
        self.assertEqual((ganancia_de_b_sin_a, ganancia_de_b_con_a), (0, 1))


def cobertura_maxima(universo, subconjuntos, k):
    mejor = 0
    for cuantos in range(min(k, len(subconjuntos)) + 1):
        for eleccion in combinations(subconjuntos, cuantos):
            mejor = max(mejor, len(set().union(*eleccion)))
    return mejor


class PruebasReduccion(unittest.TestCase):
    def test_ejemplo(self):
        caso = reducir(range(1, 6), [{1, 2, 3}, {3, 4}, {4, 5}], k=2)
        self.assertEqual(caso.tamanos, (4, 4))    # 3 subconjuntos + opción vacía
        self.assertEqual(caso.n, 5)
        self.assertEqual(optimo(caso), 5)         # {1,2,3} + {4,5}

    def test_el_optimo_coincide_en_instancias_aleatorias(self):
        for semilla in range(40):
            azar = random.Random(semilla)
            universo = range(azar.randint(1, 7))
            subconjuntos = [set(azar.sample(universo, azar.randint(0, len(universo))))
                            for _ in range(azar.randint(1, 4))]
            k = azar.randint(1, 4)
            caso = reducir(universo, subconjuntos, k)
            self.assertEqual(optimo(caso),
                             cobertura_maxima(universo, subconjuntos, k), semilla)

    def test_el_universo_puede_superar_las_12_reglas(self):
        caso = reducir(range(40), [set(range(20)), set(range(20, 40))], k=2)
        self.assertEqual((len(caso.reglas), optimo(caso)), (40, 40))


if __name__ == "__main__":
    unittest.main()
