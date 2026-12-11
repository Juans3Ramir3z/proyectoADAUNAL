"""Reducción de Maximum Coverage al problema GENERALIZADO de prompts.

Entrada: universo U, subconjuntos S_1..S_m, entero k >= 1.
Salida:  un Caso con min(k, m) categorías, todas con las opciones
         {S_1, ..., S_m, vacía}, y una instancia de una sola regla por elemento.

Entonces: máximo de elementos cubiertos con k subconjuntos
          = máximo de aciertos de una configuración.

No enumera configuraciones: el tamaño del Caso es polinomial en la entrada.
"""

from src.instancias import Caso


def reducir(universo, subconjuntos, k):
    elementos = list(universo)
    if not elementos or k < 1:
        raise ValueError("Casos degenerados (universo vacío o k < 1) se resuelven aparte")
    bit = {u: 1 << j for j, u in enumerate(elementos)}   # una regla por elemento
    opciones = tuple(sum(bit[u] for u in set(s)) for s in subconjuntos) + (0,)
    d = max(1, min(k, len(subconjuntos)))
    return Caso(
        reglas=tuple(f"elemento_{u}" for u in elementos),
        categorias=tuple(f"eleccion_{i + 1}" for i in range(d)),
        cobertura=(opciones,) * d,
        instancias=tuple(bit[u] for u in elementos),
    )
