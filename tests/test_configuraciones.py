import unittest

from src.configuraciones import (
    OPCIONES_POR_DEFECTO,
    contar,
    generar,
    identificador,
    desde_identificador,
    validar,
)


class PruebasConfiguraciones(unittest.TestCase):
    def test_conteo_por_defecto_es_3840(self):
        self.assertEqual(contar(OPCIONES_POR_DEFECTO), 3840)

    def test_conteo_es_el_producto(self):
        self.assertEqual(contar((2, 2, 3, 3, 4)), 144)
        self.assertEqual(contar((4, 4, 4, 4, 4)), 1024)

    def test_generar_produce_todas_sin_repetir(self):
        todas = list(generar(OPCIONES_POR_DEFECTO))
        self.assertEqual(len(todas), 3840)
        self.assertEqual(len(set(todas)), 3840)

    def test_orden_lexicografico(self):
        self.assertEqual(list(generar((2, 2))), [(0, 0), (0, 1), (1, 0), (1, 1)])

    def test_un_solo_candidato(self):
        self.assertEqual(list(generar((1, 1, 1))), [(0, 0, 0)])

    def test_identificador_es_la_posicion_en_el_orden(self):
        tamanos = (2, 3, 4)
        for posicion, config in enumerate(generar(tamanos)):
            self.assertEqual(identificador(config, tamanos), posicion)
            self.assertEqual(desde_identificador(posicion, tamanos), config)

    def test_identificador_fuera_de_rango(self):
        for malo in (-1, 4):
            with self.assertRaises(ValueError):
                desde_identificador(malo, (2, 2))

    def test_configuracion_invalida(self):
        for mala in [(0,), (0, 0, 0), (2, 0), (-1, 0)]:
            with self.assertRaises(ValueError, msg=mala):
                validar(mala, (2, 2))

    def test_tamanos_invalidos(self):
        for malos in [(), (4, 0), (4, -1)]:
            with self.assertRaises(ValueError, msg=malos):
                contar(malos)


if __name__ == "__main__":
    unittest.main()
