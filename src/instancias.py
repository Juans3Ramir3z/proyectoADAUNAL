"""Modelo sintético: reglas, instrucciones e instancias.

ATENCIÓN: esto es una SIMULACIÓN. No representa directamente cómo responde un LLM.

Idea: hay R reglas. Cada instrucción "cubre" algunas y cada instancia "exige"
algunas. Un conjunto de reglas se guarda como un entero (máscara de bits):
el bit j vale 1 si la regla j está en el conjunto.

    reglas = ("json", "una_palabra", "longitud")
    {"json", "longitud"}  ->  0b101  ->  5
"""

import json
import random
from dataclasses import dataclass
from math import prod

from src.configuraciones import CATEGORIAS, OPCIONES_POR_DEFECTO

REGLAS = (
    "numero_exclusivo",
    "json_valido",
    "cantidad_exacta_elementos",
    "una_palabra",
    "clasificacion_binaria",
    "longitud_maxima",
    "incluye_termino",
    "excluye_termino",
    "solo_minusculas",
    "idioma_espanol",
    "sin_markdown",
    "termina_en_punto",
)


def a_mascara(nombres, reglas):
    """Convierte una lista de nombres de reglas en un entero."""
    mascara = 0
    for nombre in nombres:
        if nombre not in reglas:
            raise ValueError(f"Regla desconocida: {nombre!r}")
        mascara |= 1 << reglas.index(nombre)  # enciende el bit de esa regla
    return mascara


def a_nombres(mascara, reglas):
    """Operación inversa de `a_mascara`."""
    return [nombre for j, nombre in enumerate(reglas) if mascara & (1 << j)]


@dataclass(frozen=True)
class Caso:
    """Un problema completo. Es inmutable (frozen)."""

    reglas: tuple       # nombres de las R reglas
    categorias: tuple   # nombres de las d categorías
    cobertura: tuple    # cobertura[i][o] = máscara de la opción o de la categoría i
    instancias: tuple   # instancias[t] = máscara de reglas que exige la instancia t

    def __post_init__(self):
        if not self.instancias:
            raise ValueError("Se necesita al menos una instancia (n >= 1)")
        if any(m == 0 for m in self.instancias):
            raise ValueError("Cada instancia debe exigir al menos una regla")
        if not self.cobertura or len(self.cobertura) != len(self.categorias):
            raise ValueError("Debe haber una lista de opciones por cada categoría")
        if any(len(opciones) == 0 for opciones in self.cobertura):
            raise ValueError("Cada categoría necesita al menos una opción")

    @property
    def tamanos(self):
        """(k_1, ..., k_d)"""
        return tuple(len(opciones) for opciones in self.cobertura)

    @property
    def n(self):
        """Número de instancias."""
        return len(self.instancias)

    @property
    def M(self):
        """Número de configuraciones."""
        return prod(self.tamanos)


def generar_caso(
    semilla,
    n,
    tamanos=OPCIONES_POR_DEFECTO,
    reglas_por_instancia=(1, 1),
    cobertura_max=2,
    reglas=REGLAS,
):
    """Genera un caso reproducible.

    reglas_por_instancia: (mínimo, máximo) de reglas que exige cada instancia.
                          (1, 1) = escenario de una regla; (2, 3) = varias.
    cobertura_max:        cada instrucción cubre entre 0 y este número de reglas.
    """
    minimo, maximo = reglas_por_instancia
    if not 1 <= minimo <= maximo <= len(reglas):
        raise ValueError(f"Rango de reglas por instancia inválido: {reglas_por_instancia}")
    if not 0 <= cobertura_max <= len(reglas):
        raise ValueError(f"cobertura_max inválido: {cobertura_max}")

    # Dos generadores independientes: cambiar n no altera las instrucciones
    # ni las primeras instancias.
    azar_instrucciones = random.Random(f"instrucciones-{semilla}")
    azar_instancias = random.Random(f"instancias-{semilla}")

    def mascara_al_azar(azar, cuantas):
        return a_mascara(azar.sample(reglas, cuantas), reglas)

    cobertura = tuple(
        tuple(
            mascara_al_azar(azar_instrucciones, azar_instrucciones.randint(0, cobertura_max))
            for _ in range(k)
        )
        for k in tamanos
    )
    instancias = tuple(
        mascara_al_azar(azar_instancias, azar_instancias.randint(minimo, maximo))
        for _ in range(n)
    )
    categorias = tuple(
        CATEGORIAS[i] if i < len(CATEGORIAS) else f"Categoria{i + 1}"
        for i in range(len(tamanos))
    )
    return Caso(tuple(reglas), categorias, cobertura, instancias)


def generar_caso_satisfacible(
    semilla,
    n,
    tamanos=OPCIONES_POR_DEFECTO,
    reglas_por_instancia=(1, 1),
    cobertura_max=2,
    reglas=REGLAS,
):
    """Como `generar_caso`, pero toda instancia la resuelve ALGUNA configuración.

    Para cada instancia se sortea una configuración "testigo" y sus exigencias
    se eligen entre las reglas que esa configuración cubre. No enumera las M.
    Las instrucciones son las mismas de `generar_caso` con la misma semilla.
    Distintas instancias pueden tener testigos distintos: el óptimo no es 100 %.
    """
    base = generar_caso(semilla, 1, tamanos, reglas_por_instancia, cobertura_max, reglas)
    minimo, maximo = reglas_por_instancia
    azar = random.Random(f"satisfacibles-{semilla}")
    instancias = []
    intentos = 0
    while len(instancias) < n:
        intentos += 1
        if intentos > 1000 * n:
            raise ValueError("Ninguna configuración cubre suficientes reglas")
        cubiertas = 0
        for opciones in base.cobertura:             # configuración testigo
            cubiertas |= azar.choice(opciones)
        disponibles = a_nombres(cubiertas, base.reglas)
        if len(disponibles) < minimo:
            continue
        cuantas = azar.randint(minimo, min(maximo, len(disponibles)))
        instancias.append(a_mascara(azar.sample(disponibles, cuantas), base.reglas))
    return Caso(base.reglas, base.categorias, base.cobertura, tuple(instancias))


def generar_peor_caso(tamanos, n):
    """Caso donde NINGUNA poda ahorra nada, de cualquier tamaño.

    Cada instancia exige las reglas a Y b. Solo la última categoría las ofrece,
    pero en opciones distintas: la cota siempre promete n aciertos y ninguna
    configuración logra ni uno.
    """
    if not tamanos or tamanos[-1] < 2:
        raise ValueError("La última categoría necesita al menos 2 opciones")
    *primeras, ultima = tamanos
    cobertura_ultima = tuple(0b01 if o % 2 == 0 else 0b10 for o in range(ultima))
    tabla = tuple((0,) * k for k in primeras) + (cobertura_ultima,)
    categorias = tuple(f"c{i}" for i in range(len(tamanos)))
    return Caso(("a", "b"), categorias, tabla, (0b11,) * n)


def guardar_caso(caso, ruta):
    """Escribe el caso en JSON usando nombres de reglas (legible y editable)."""
    datos = {
        "reglas": list(caso.reglas),
        "categorias": [
            {"nombre": nombre, "opciones": [a_nombres(m, caso.reglas) for m in opciones]}
            for nombre, opciones in zip(caso.categorias, caso.cobertura)
        ],
        "instancias": [a_nombres(m, caso.reglas) for m in caso.instancias],
    }
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=1, ensure_ascii=False)


def cargar_caso(ruta):
    """Lee un caso desde un archivo JSON."""
    with open(ruta, encoding="utf-8") as archivo:
        datos = json.load(archivo)
    reglas = tuple(datos["reglas"])
    return Caso(
        reglas=reglas,
        categorias=tuple(c["nombre"] for c in datos["categorias"]),
        cobertura=tuple(
            tuple(a_mascara(opcion, reglas) for opcion in c["opciones"])
            for c in datos["categorias"]
        ),
        instancias=tuple(a_mascara(i, reglas) for i in datos["instancias"]),
    )
