import unittest

from src.instancias import Caso, generar_caso, generar_caso_satisfacible
from src.validacion import clasificar_instancias


class PruebasSatisfacibilidad(unittest.TestCase):
    def test_distingue_los_dos_tipos_de_imposibilidad(self):
        # a y b solo se ofrecen en la misma categoría (opciones distintas); c nadie
        caso = Caso(("a", "b", "c"), ("x",), ((0b001, 0b010),),
                    (0b001, 0b011, 0b100, 0b101))
        self.assertEqual(clasificar_instancias(caso),
                         {"satisfacibles": 1, "incompatibles": 1, "sin_regla": 2})

    def test_el_escenario_satisfacible_no_tiene_instancias_imposibles(self):
        for semilla in range(5):
            for reglas in [(1, 1), (2, 3)]:
                caso = generar_caso_satisfacible(semilla, n=40, tamanos=(3, 4, 3),
                                                 reglas_por_instancia=reglas)
                self.assertEqual(clasificar_instancias(caso)["satisfacibles"], 40)
                for m in caso.instancias:
                    self.assertTrue(reglas[0] <= bin(m).count("1") <= reglas[1])

    def test_es_reproducible_y_conserva_las_instrucciones(self):
        a = generar_caso_satisfacible(4, n=20)
        self.assertEqual(a, generar_caso_satisfacible(4, n=20))
        self.assertEqual(a.cobertura, generar_caso(4, n=20).cobertura)

    def test_error_si_es_imposible_construirlo(self):
        with self.assertRaises(ValueError):
            generar_caso_satisfacible(1, n=5, tamanos=(2,), cobertura_max=0)


if __name__ == "__main__":
    unittest.main()
