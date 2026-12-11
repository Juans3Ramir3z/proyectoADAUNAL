"""Pruebas de integración: ejecutan el programa como lo haría el usuario."""

import os
import subprocess
import sys
import tempfile
import unittest


def ejecutar(*argumentos):
    return subprocess.run(
        [sys.executable, "-m", "src.main", *argumentos],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class PruebasConsola(unittest.TestCase):
    def test_resumen_de_un_caso_desde_archivo(self):
        r = ejecutar("--caso", "casos/ejemplo_manual.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("M = 4", r.stdout)
        self.assertIn("n = 4", r.stdout)

    def test_evaluar_una_configuracion(self):
        r = ejecutar("--caso", "casos/ejemplo_manual.json", "--config", "0,0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Aciertos: 3 de 4", r.stdout)
        self.assertIn("Consultas usadas: 4", r.stdout)

    def test_presupuesto_insuficiente_no_reporta_precision(self):
        r = ejecutar("--caso", "casos/ejemplo_manual.json", "--config", "0,0",
                     "--presupuesto", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("INCOMPLETA", r.stdout)
        self.assertIn("Consultas usadas: 2", r.stdout)
        self.assertNotIn("Precisión:", r.stdout)

    def test_presupuesto_cero_no_inventa_puntuacion(self):
        r = ejecutar("--caso", "casos/ejemplo_manual.json", "--config", "0,0",
                     "--presupuesto", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Sin evidencia", r.stdout)
        self.assertNotIn("Precisión:", r.stdout)

    def test_generar_y_guardar_un_caso(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "nuevo.json")
            r = ejecutar("--semilla", "1", "--n", "25", "--guardar", ruta)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("M = 3840", r.stdout)
            self.assertTrue(os.path.exists(ruta))

    def test_error_claro_si_la_configuracion_no_existe(self):
        r = ejecutar("--caso", "casos/ejemplo_manual.json", "--config", "9,9")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no válida", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class PruebasAlgoritmosPorConsola(unittest.TestCase):
    def correr(self, *extra):
        r = ejecutar("--caso", "casos/ejemplo_manual.json", *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_fuerza_bruta(self):
        salida = self.correr("--algoritmo", "fuerza_bruta")
        self.assertIn("ÓPTIMO CERTIFICADO", salida)
        self.assertIn("Aciertos: 3 de 4", salida)
        self.assertIn("Consultas nuevas: 16", salida)
        self.assertIn("Consultas de validación (aparte): 4", salida)

    def test_backtracking_con_traza(self):
        salida = self.correr("--algoritmo", "backtracking", "--traza")
        self.assertIn("Consultas nuevas: 7", salida)
        self.assertIn("[1] PODA: cota 2 <= mejor 3", salida)
        self.assertIn("[0,1] hoja cortada tras 3 consultas", salida)

    def test_comparar_usa_estados_independientes(self):
        salida = self.correr("--algoritmo", "comparar")
        self.assertIn("Consultas nuevas: 16", salida)
        self.assertIn("Consultas nuevas: 7", salida)
        self.assertIn("Mismo valor óptimo: sí", salida)

    def test_sin_presupuesto_no_inventa_resultado(self):
        salida = self.correr("--algoritmo", "comparar", "--presupuesto", "0")
        self.assertIn("SIN SOLUCIÓN", salida)
        self.assertNotIn("Aciertos:", salida)
        self.assertNotIn("Mismo valor óptimo: sí", salida)


class PruebasHeuristicosPorConsola(unittest.TestCase):
    def correr(self, caso, *extra):
        r = ejecutar("--caso", f"casos/{caso}.json", *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_halving_muestra_eliminacion_prematura(self):
        salida = self.correr("eliminacion_prematura", "--algoritmo", "halving",
                             "--sin-barajar", "--traza")
        self.assertIn("ronda 0: 4 candidatos, 2 instancias", salida)
        self.assertIn("Estimado en la búsqueda: 2 de 4 instancias", salida)
        self.assertIn("Validación posterior: 2 de 8", salida)
        self.assertIn("NO CERTIFICADO", salida)

    def test_coordinate_desde_un_inicio_dado(self):
        salida = self.correr("optimo_local", "--algoritmo", "coordinate",
                             "--inicial", "1,0", "--traza")
        self.assertIn("Motivo de parada: convergencia", salida)
        self.assertIn("Completo durante la búsqueda: 8 de 10", salida)

    def test_coordinate_con_limite_de_pasadas(self):
        salida = self.correr("optimo_local", "--algoritmo", "coordinate",
                             "--inicial", "1,0", "--pasadas", "1")
        self.assertIn("Motivo de parada: límite de pasadas", salida)

    def test_uniforme(self):
        salida = self.correr("optimo_local", "--algoritmo", "uniforme",
                             "--presupuesto", "10")
        self.assertIn("Consultas nuevas: 10", salida)
        self.assertIn("Estimado en la búsqueda", salida)

    def test_comparar_incluye_los_cinco(self):
        salida = self.correr("optimo_local", "--algoritmo", "comparar")
        for nombre in ("fuerza_bruta", "backtracking", "successive_halving",
                       "coordinate_search", "reparto_uniforme"):
            self.assertIn(f"=== {nombre}", salida)
        self.assertIn("Tabla resumen", salida)

    def test_generar_escenario_satisfacible(self):
        r = ejecutar("--semilla", "1", "--n", "20", "--satisfacibles")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("n = 20", r.stdout)


if __name__ == "__main__":
    unittest.main()
