# Búsqueda Algorítmica y Optimización bajo Presupuesto Limitado para la Configuración de Prompts

Proyecto final de Análisis y Diseño de Algoritmos (UNAL 2026-2).

Implementación en Python, con sus pruebas y mediciones experimentales. El informe técnico se entrega por separado.

## 1. El problema

Un prompt se arma eligiendo **una instrucción por cada categoría**: Rol, Estrategia, Formato, Verificación y Recordatorio. Con 4, 4, 4, 6 y 10 opciones hay **3840 configuraciones**.

Una **consulta** prueba una configuración sobre una instancia y devuelve 1 (cumple todas las reglas) o 0. Con 150 instancias, probar todo cuesta 576 000 consultas. El objetivo es elegir la configuración de mayor precisión sin pasar de un **presupuesto B** de consultas.

## 2. Cómo funciona

```text
caso (instrucciones + instancias)
        │
        ▼
   Evaluador  ── responde 0 o 1, cobra cada consulta y nunca excede B
        ▲
        │ consultas
   Algoritmo de búsqueda
        │
        ▼
configuración elegida + consultas usadas + estado
```

El evaluador es **sintético** (una simulación, no un modelo de lenguaje real): cada instrucción cubre algunas de 12 reglas, y una configuración acierta una instancia si sus instrucciones cubren todas las reglas que la instancia exige.

| Algoritmo | Tipo | Idea | Archivo |
|---|---|---|---|
| Fuerza bruta | exacto (referencia) | prueba todo | `src/fuerza_bruta.py` |
| Backtracking con poda | exacto | recorre un árbol y corta las ramas que no pueden superar lo mejor encontrado | `src/backtracking.py` |
| Successive Halving | heurístico | torneo: elimina la mitad en cada ronda y da más instancias a las que quedan | `src/successive_halving.py` |
| Coordinate Search | heurístico | cambia una categoría a la vez y acepta solo mejoras | `src/coordinate_search.py` |
| Reparto uniforme | línea base | las mismas consultas para todas | `src/reparto_uniforme.py` |

La reducción desde Maximum Coverage está implementada en `src/reduccion.py` y se comprueba en `tests/test_teoria.py`.

## 3. Cómo ejecutarlo

Requiere Python 3.10 o superior (probado con 3.13.0). Los algoritmos usan solo la biblioteca estándar. Todos los comandos se ejecutan desde esta carpeta.

```bash
# Ejemplo pequeño, paso a paso: se ve cómo poda Backtracking
python -m src.main --caso casos/ejemplo_manual.json --algoritmo backtracking --traza

# Los cinco algoritmos sobre el ejemplo pequeño
python -m src.main --caso casos/ejemplo_manual.json --algoritmo comparar

# Caso grande (3840 configuraciones, 150 instancias) con presupuesto limitado
python -m src.main --caso casos/una_regla_s1.json --algoritmo comparar --presupuesto 31380

# Generar instancias sintéticas de otro tamaño
python -m src.main --semilla 1 --n 300 --algoritmo comparar

# Pruebas automáticas
python -m unittest
```

Opciones principales:

| Opción | Significado |
|---|---|
| `--n` | número de instancias |
| `--opciones 4 4 4 6 10` | opciones por categoría |
| `--semilla` | semilla del generador (resultados reproducibles) |
| `--reglas MIN MAX` | reglas que exige cada instancia |
| `--presupuesto` | máximo de consultas B |
| `--algoritmo` | `fuerza_bruta`, `backtracking`, `halving`, `coordinate`, `uniforme` o `comparar` |
| `--caso` | usar un caso guardado en JSON |
| `--traza` | mostrar las decisiones paso a paso |

## 4. Experimentos

```bash
pip install -r requirements.txt     # matplotlib, solo para las gráficas
python -m experimentos.resumen      # tablas a partir de los datos incluidos
python -m experimentos.graficas     # vuelve a generar las figuras
python -m experimentos.campana      # repite todas las mediciones (unos 25 minutos; sobrescribe los CSV)
```

La campaña usa 7 tamaños de n (10, 25, 50, 100, 150, 300 y 600). La gráfica de **tiempo contra n** es `resultados/graficas/01_tiempo_vs_n.png`; el contraste con la complejidad teórica es `resultados/graficas/03_tiempo_normalizado.png`.

Las consultas y las precisiones son reproducibles; los tiempos dependen de la máquina (ver `resultados/datos/entorno.json`).

## 5. Contenido

| Carpeta o archivo | Contenido |
|---|---|
| `src/` | código de los algoritmos |
| `casos/` | casos de ejemplo en JSON |
| `experimentos/` | mediciones y gráficas |
| `resultados/datos/` | datos originales (CSV) |
| `resultados/graficas/` | figuras |
| `tests/` | comprobaciones automáticas: `python -m unittest` |
