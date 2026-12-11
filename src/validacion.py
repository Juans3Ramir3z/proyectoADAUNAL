"""Validación POSTERIOR a la búsqueda. No es parte de ningún algoritmo.

Mira la respuesta correcta sin pagar presupuesto, así que solo se usa para
reportar resultados, hacer experimentos y probar el código. Sus consultas se
informan por separado. Los algoritmos de búsqueda tienen prohibido importar
este módulo (lo comprueba tests/test_sin_evaluaciones_gratis.py).
"""

from src.configuraciones import generar
from src.evaluador import cobertura, evaluar


def clasificar_instancias(caso):
    """Cuenta instancias satisfacibles e imposibles (y por qué).

    sin_regla:     exigen una regla que NINGUNA instrucción cubre.
    incompatibles: cada regla existe, pero ninguna configuración las junta,
                   porque solo se elige una opción por categoría.

    Enumera las M configuraciones: tiempo O(M*d + M*n). Solo para estudiar los
    casos generados; ningún algoritmo de búsqueda recibe esta información.
    """
    todo = 0
    for opciones in caso.cobertura:
        for mascara in opciones:
            todo |= mascara
    coberturas = {cobertura(caso, c) for c in generar(caso.tamanos)}
    conteo = {"satisfacibles": 0, "incompatibles": 0, "sin_regla": 0}
    for exigidas in caso.instancias:
        if exigidas & ~todo:
            conteo["sin_regla"] += 1
        elif any(exigidas & ~c == 0 for c in coberturas):
            conteo["satisfacibles"] += 1
        else:
            conteo["incompatibles"] += 1
    return conteo


def aciertos_completos(caso, config):
    """Instancias (de las n) que aprueba `config`. Cuesta n consultas de validación."""
    return sum(evaluar(caso, config, t) for t in range(caso.n))
