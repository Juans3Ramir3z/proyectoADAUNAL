import os
import tempfile
import unittest

from src.instancias import (
    REGLAS,
    Caso,
    a_mascara,
    a_nombres,
    cargar_caso,
    generar_caso,
    guardar_caso,
)


def cantidad_de_reglas(mascara):
    return bin(mascara).count("1")


class PruebasMascaras(unittest.TestCase):
    def test_cada_regla_es_un_bit(self):
        reglas = ("a", "b", "c")
        self.assertEqual(a_mascara([], reglas), 0b000)
        self.assertEqual(a_mascara(["a"], reglas), 0b001)
        self.assertEqual(a_mascara(["a", "c"], reglas), 0b101)

    def test_de_mascara_a_nombres(self):
        self.assertEqual(a_nombres(0b101, ("a", "b", "c")), ["a", "c"])

    def test_regla_desconocida(self):
        with self.assertRaises(ValueError):
            a_mascara(["z"], ("a", "b"))


class PruebasGenerador(unittest.TestCase):
    def test_hay_doce_reglas_distintas(self):
        self.assertEqual(len(set(REGLAS)), 12)

    def test_dimensiones(self):
        caso = generar_caso(semilla=1, n=150)
        self.assertEqual(caso.tamanos, (4, 4, 4, 6, 10))
        self.assertEqual(caso.n, 150)
        self.assertEqual(caso.M, 3840)

    def test_misma_semilla_mismo_caso(self):
        self.assertEqual(generar_caso(semilla=7, n=50), generar_caso(semilla=7, n=50))

    def test_semillas_distintas_casos_distintos(self):
        self.assertNotEqual(generar_caso(semilla=1, n=50), generar_caso(semilla=2, n=50))

    def test_al_crecer_n_se_conservan_las_primeras_instancias(self):
        corto = generar_caso(semilla=3, n=10)
        largo = generar_caso(semilla=3, n=150)
        self.assertEqual(largo.instancias[:10], corto.instancias)
        self.assertEqual(largo.cobertura, corto.cobertura)

    def test_escenario_una_regla(self):
        caso = generar_caso(semilla=1, n=100, reglas_por_instancia=(1, 1))
        self.assertTrue(all(cantidad_de_reglas(m) == 1 for m in caso.instancias))

    def test_escenario_multiples_reglas(self):
        caso = generar_caso(semilla=1, n=100, reglas_por_instancia=(2, 3))
        self.assertTrue(all(2 <= cantidad_de_reglas(m) <= 3 for m in caso.instancias))

    def test_cada_instruccion_cubre_a_lo_sumo_el_maximo(self):
        caso = generar_caso(semilla=1, n=10, cobertura_max=2)
        for categoria in caso.cobertura:
            for mascara in categoria:
                self.assertLessEqual(cantidad_de_reglas(mascara), 2)

    def test_tamanos_parametrizables(self):
        caso = generar_caso(semilla=1, n=10, tamanos=(2, 3, 2, 2, 2, 5))
        self.assertEqual(caso.tamanos, (2, 3, 2, 2, 2, 5))
        self.assertEqual(len(caso.categorias), 6)

    def test_n_cero_se_rechaza(self):
        with self.assertRaises(ValueError):
            generar_caso(semilla=1, n=0)

    def test_rango_de_reglas_invalido(self):
        for malo in [(0, 1), (3, 2), (1, 13)]:
            with self.assertRaises(ValueError, msg=malo):
                generar_caso(semilla=1, n=5, reglas_por_instancia=malo)


class PruebasCaso(unittest.TestCase):
    def test_sin_instancias_se_rechaza(self):
        with self.assertRaises(ValueError):
            Caso(reglas=("a",), categorias=("c",), cobertura=((1,),), instancias=())

    def test_categoria_sin_opciones_se_rechaza(self):
        with self.assertRaises(ValueError):
            Caso(reglas=("a",), categorias=("c",), cobertura=((),), instancias=(1,))

    def test_instancia_sin_reglas_se_rechaza(self):
        with self.assertRaises(ValueError):
            Caso(reglas=("a",), categorias=("c",), cobertura=((1,),), instancias=(0,))


class PruebasArchivos(unittest.TestCase):
    def test_guardar_y_cargar_devuelve_el_mismo_caso(self):
        caso = generar_caso(semilla=5, n=20)
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "caso.json")
            guardar_caso(caso, ruta)
            self.assertEqual(cargar_caso(ruta), caso)


if __name__ == "__main__":
    unittest.main()
