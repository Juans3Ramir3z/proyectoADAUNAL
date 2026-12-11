# Resumen de la campaña (generado por experimentos/resumen.py)

Filas revisadas por los controles de consistencia: 2094. Ningún algoritmo excedió B.

Filas por archivo: exp_n 210, exp_m 200, exp_presupuesto 1600, exp_poda 84.


## T1. Tiempo en el peor caso según n (M = 3840), segundos, media de 3

| n | Fuerza bruta | Backtracking | Successive Halving | Coordinate Search | Reparto uniforme |
|---|---|---|---|---|---|
| 10 | 0.224 | 0.260 | 0.103 | 0.002 | 0.227 |
| 25 | 0.603 | 0.600 | 0.132 | 0.004 | 0.594 |
| 50 | 1.101 | 1.190 | 0.153 | 0.006 | 1.118 |
| 100 | 2.256 | 2.451 | 0.177 | 0.014 | 2.432 |
| 150 | 3.498 | 3.701 | 0.188 | 0.022 | 3.473 |
| 300 | 7.283 | 7.520 | 0.219 | 0.041 | 7.192 |
| 600 | 13.820 | 15.570 | 0.286 | 0.085 | 14.035 |


## T2. Tiempo en el peor caso según M (n = 150), segundos, media de 3

| M | opciones | Fuerza bruta | Backtracking | Successive Halving | Coordinate Search | Reparto uniforme |
|---|---|---|---|---|---|---|
| 32 | 2x2x2x2x2 | 0.029 | 0.032 | 0.001 | 0.006 | 0.029 |
| 144 | 2x2x3x3x4 | 0.127 | 0.133 | 0.009 | 0.009 | 0.125 |
| 256 | 2x2x4x4x4 | 0.222 | 0.242 | 0.012 | 0.009 | 0.225 |
| 1024 | 4x4x4x4x4 | 0.948 | 0.965 | 0.054 | 0.013 | 0.920 |
| 3840 | 4x4x4x6x10 | 3.615 | 3.866 | 0.191 | 0.023 | 3.494 |


## T3. Tiempo normalizado t/(M·n) en el peor caso, microsegundos

| tamaño | Fuerza bruta | Backtracking |
|---|---|---|
| M=3840, n=10 | 5.822 | 6.773 |
| M=3840, n=25 | 6.277 | 6.246 |
| M=3840, n=50 | 5.732 | 6.196 |
| M=3840, n=100 | 5.875 | 6.383 |
| M=3840, n=150 | 6.072 | 6.426 |
| M=3840, n=300 | 6.322 | 6.528 |
| M=3840, n=600 | 5.998 | 6.758 |
| M=32, n=150 | 5.971 | 6.621 |
| M=144, n=150 | 5.880 | 6.173 |
| M=256, n=150 | 5.789 | 6.303 |
| M=1024, n=150 | 6.170 | 6.281 |
| M=3840, n=150 | 6.275 | 6.712 |


## T4. Una regla, M = 3840, B = M·n, medias de 5 semillas, según n

| n | algoritmo | consultas | tiempo (s) | brecha (puntos) |
|---|---|---|---|---|
| 10 | Backtracking | 3221 | 0.024 | 0.00 |
| 10 | Successive Halving | 16320 | 0.109 | 0.00 |
| 10 | Coordinate Search | 400 | 0.003 | 0.00 |
| 25 | Backtracking | 24908 | 0.161 | 0.00 |
| 25 | Successive Halving | 21360 | 0.133 | 0.00 |
| 25 | Coordinate Search | 955 | 0.007 | 1.60 |
| 50 | Backtracking | 57689 | 0.367 | 0.00 |
| 50 | Successive Halving | 25200 | 0.158 | 0.40 |
| 50 | Coordinate Search | 1820 | 0.014 | 3.60 |
| 100 | Backtracking | 155753 | 1.114 | 0.00 |
| 100 | Successive Halving | 29040 | 0.198 | 1.00 |
| 100 | Coordinate Search | 3720 | 0.028 | 2.80 |
| 150 | Backtracking | 235581 | 1.552 | 0.00 |
| 150 | Successive Halving | 31380 | 0.205 | 0.40 |
| 150 | Coordinate Search | 5640 | 0.045 | 0.67 |
| 300 | Backtracking | 479972 | 3.191 | 0.00 |
| 300 | Successive Halving | 35220 | 0.230 | 0.00 |
| 300 | Coordinate Search | 12720 | 0.089 | 0.93 |
| 600 | Backtracking | 1003812 | 6.927 | 0.00 |
| 600 | Successive Halving | 39104 | 0.261 | 0.50 |
| 600 | Coordinate Search | 22200 | 0.181 | 2.50 |


## T5. Una regla, n = 150, B = M·n, medias de 5 semillas, según M

| M | algoritmo | consultas | tiempo (s) | brecha (puntos) |
|---|---|---|---|---|
| 32 | Fuerza bruta | 4800 | 0.029 | 0.00 |
| 32 | Backtracking | 1136 | 0.008 | 0.00 |
| 32 | Successive Halving | 192 | 0.002 | 3.60 |
| 32 | Coordinate Search | 1170 | 0.009 | 0.93 |
| 32 | Reparto uniforme | 4800 | 0.031 | 0.00 |
| 144 | Fuerza bruta | 21600 | 0.163 | 0.00 |
| 144 | Backtracking | 6710 | 0.056 | 0.00 |
| 144 | Successive Halving | 1260 | 0.013 | 1.60 |
| 144 | Coordinate Search | 2340 | 0.030 | 0.00 |
| 144 | Reparto uniforme | 21600 | 0.195 | 0.00 |
| 256 | Fuerza bruta | 38400 | 0.230 | 0.00 |
| 256 | Backtracking | 12142 | 0.087 | 0.00 |
| 256 | Successive Halving | 2092 | 0.013 | 5.20 |
| 256 | Coordinate Search | 3300 | 0.025 | 0.00 |
| 256 | Reparto uniforme | 38400 | 0.256 | 0.00 |
| 1024 | Fuerza bruta | 153600 | 0.976 | 0.00 |
| 1024 | Backtracking | 13398 | 0.089 | 0.00 |
| 1024 | Successive Halving | 8368 | 0.057 | 1.47 |
| 1024 | Coordinate Search | 4020 | 0.028 | 2.13 |
| 1024 | Reparto uniforme | 153600 | 0.968 | 0.00 |
| 3840 | Fuerza bruta | 576000 | 3.905 | 0.00 |
| 3840 | Backtracking | 235581 | 1.883 | 0.00 |
| 3840 | Successive Halving | 31380 | 0.229 | 0.40 |
| 3840 | Coordinate Search | 5640 | 0.041 | 0.67 |
| 3840 | Reparto uniforme | 576000 | 4.258 | 0.00 |


## T6. Experimento de presupuesto (M = 3840, n = 150, 10 semillas)


### Una regla por instancia

| B | algoritmo | consultas usadas | con solución | precisión (%) | brecha media | brecha máxima | alcanza el óptimo |
|---|---|---|---|---|---|---|---|
| 1000 | Fuerza bruta | 1000 | 10/10 | 45.1 | 25.47 | 35.33 | 0/10 |
| 1000 | Backtracking | 1000 | 10/10 | 45.2 | 25.33 | 35.33 | 0/10 |
| 1000 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 1000 | Coordinate Search | 1000 | 10/10 | 47.7 | 22.87 | 36.67 | 0/10 |
| 1000 | Reparto uniforme | 1000 | 10/10 | 36.9 | 33.60 | 44.00 | 0/10 |
| 3840 | Fuerza bruta | 3840 | 10/10 | 53.3 | 17.27 | 27.33 | 1/10 |
| 3840 | Backtracking | 3840 | 10/10 | 53.3 | 17.20 | 27.33 | 1/10 |
| 3840 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 3840 | Coordinate Search | 3840 | 10/10 | 69.8 | 0.73 | 2.67 | 6/10 |
| 3840 | Reparto uniforme | 3840 | 10/10 | 39.3 | 31.27 | 38.67 | 0/10 |
| 7680 | Fuerza bruta | 7680 | 10/10 | 55.3 | 15.20 | 27.33 | 1/10 |
| 7680 | Backtracking | 7680 | 10/10 | 57.1 | 13.47 | 27.33 | 1/10 |
| 7680 | Successive Halving | 7680 | 10/10 | 44.8 | 25.73 | 36.00 | 0/10 |
| 7680 | Coordinate Search | 5718 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 7680 | Reparto uniforme | 7680 | 10/10 | 44.8 | 25.73 | 36.00 | 0/10 |
| 15360 | Fuerza bruta | 15360 | 10/10 | 61.1 | 9.47 | 21.33 | 2/10 |
| 15360 | Backtracking | 15360 | 10/10 | 62.0 | 8.53 | 21.33 | 2/10 |
| 15360 | Successive Halving | 15360 | 10/10 | 57.5 | 13.00 | 22.00 | 0/10 |
| 15360 | Coordinate Search | 5775 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 15360 | Reparto uniforme | 15360 | 10/10 | 53.4 | 17.13 | 28.67 | 0/10 |
| 31380 | Fuerza bruta | 31380 | 10/10 | 63.4 | 7.13 | 20.00 | 2/10 |
| 31380 | Backtracking | 30631 | 10/10 | 64.7 | 5.80 | 20.00 | 2/10 |
| 31380 | Successive Halving | 31380 | 10/10 | 69.7 | 0.80 | 6.00 | 8/10 |
| 31380 | Coordinate Search | 5775 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 31380 | Reparto uniforme | 31380 | 10/10 | 59.7 | 10.87 | 26.00 | 1/10 |
| 62760 | Fuerza bruta | 62760 | 10/10 | 64.9 | 5.60 | 20.00 | 3/10 |
| 62760 | Backtracking | 58873 | 10/10 | 66.7 | 3.87 | 20.00 | 6/10 |
| 62760 | Successive Halving | 31380 | 10/10 | 69.7 | 0.80 | 6.00 | 8/10 |
| 62760 | Coordinate Search | 5775 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 62760 | Reparto uniforme | 62760 | 10/10 | 65.8 | 4.73 | 12.67 | 4/10 |
| 144000 | Fuerza bruta | 144000 | 10/10 | 67.5 | 3.00 | 12.00 | 6/10 |
| 144000 | Backtracking | 113300 | 10/10 | 69.3 | 1.27 | 12.00 | 8/10 |
| 144000 | Successive Halving | 31380 | 10/10 | 69.7 | 0.80 | 6.00 | 8/10 |
| 144000 | Coordinate Search | 5775 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 144000 | Reparto uniforme | 144000 | 10/10 | 69.3 | 1.27 | 6.67 | 6/10 |
| 576000 | Fuerza bruta | 576000 | 10/10 | 70.5 | 0.00 | 0.00 | 10/10 |
| 576000 | Backtracking | 188611 | 10/10 | 70.5 | 0.00 | 0.00 | 10/10 |
| 576000 | Successive Halving | 31380 | 10/10 | 69.7 | 0.80 | 6.00 | 8/10 |
| 576000 | Coordinate Search | 5775 | 10/10 | 70.1 | 0.47 | 2.67 | 7/10 |
| 576000 | Reparto uniforme | 576000 | 10/10 | 70.5 | 0.00 | 0.00 | 10/10 |


### 2 a 3 reglas por instancia

| B | algoritmo | consultas usadas | con solución | precisión (%) | brecha media | brecha máxima | alcanza el óptimo |
|---|---|---|---|---|---|---|---|
| 1000 | Fuerza bruta | 1000 | 10/10 | 14.3 | 27.40 | 36.67 | 0/10 |
| 1000 | Backtracking | 1000 | 10/10 | 14.3 | 27.40 | 36.67 | 0/10 |
| 1000 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 1000 | Coordinate Search | 1000 | 10/10 | 16.4 | 25.27 | 34.67 | 0/10 |
| 1000 | Reparto uniforme | 1000 | 10/10 | 15.0 | 26.67 | 41.33 | 0/10 |
| 3840 | Fuerza bruta | 3840 | 10/10 | 21.0 | 20.67 | 32.67 | 0/10 |
| 3840 | Backtracking | 3840 | 10/10 | 21.1 | 20.60 | 32.67 | 0/10 |
| 3840 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 3840 | Coordinate Search | 3840 | 10/10 | 39.3 | 2.40 | 7.33 | 4/10 |
| 3840 | Reparto uniforme | 3840 | 10/10 | 14.6 | 27.07 | 41.33 | 0/10 |
| 7680 | Fuerza bruta | 7680 | 10/10 | 22.7 | 18.93 | 32.67 | 0/10 |
| 7680 | Backtracking | 7680 | 10/10 | 23.2 | 18.47 | 32.67 | 1/10 |
| 7680 | Successive Halving | 7680 | 10/10 | 21.5 | 20.20 | 42.00 | 1/10 |
| 7680 | Coordinate Search | 5628 | 10/10 | 39.7 | 2.00 | 7.33 | 4/10 |
| 7680 | Reparto uniforme | 7680 | 10/10 | 21.5 | 20.20 | 42.00 | 1/10 |
| 15360 | Fuerza bruta | 15360 | 10/10 | 28.1 | 13.60 | 29.33 | 1/10 |
| 15360 | Backtracking | 15190 | 10/10 | 28.6 | 13.07 | 29.33 | 2/10 |
| 15360 | Successive Halving | 15360 | 10/10 | 32.5 | 9.20 | 25.33 | 0/10 |
| 15360 | Coordinate Search | 6285 | 10/10 | 39.9 | 1.73 | 7.33 | 5/10 |
| 15360 | Reparto uniforme | 15360 | 10/10 | 24.5 | 17.13 | 32.00 | 1/10 |
| 31380 | Fuerza bruta | 31380 | 10/10 | 31.1 | 10.60 | 28.67 | 1/10 |
| 31380 | Backtracking | 29608 | 10/10 | 33.3 | 8.33 | 28.67 | 2/10 |
| 31380 | Successive Halving | 31380 | 10/10 | 41.3 | 0.33 | 2.00 | 8/10 |
| 31380 | Coordinate Search | 6285 | 10/10 | 39.9 | 1.73 | 7.33 | 5/10 |
| 31380 | Reparto uniforme | 31380 | 10/10 | 32.7 | 8.93 | 25.33 | 0/10 |
| 62760 | Fuerza bruta | 62760 | 10/10 | 34.2 | 7.47 | 28.67 | 3/10 |
| 62760 | Backtracking | 57850 | 10/10 | 35.3 | 6.40 | 28.67 | 3/10 |
| 62760 | Successive Halving | 31380 | 10/10 | 41.3 | 0.33 | 2.00 | 8/10 |
| 62760 | Coordinate Search | 6285 | 10/10 | 39.9 | 1.73 | 7.33 | 5/10 |
| 62760 | Reparto uniforme | 62760 | 10/10 | 36.7 | 5.00 | 15.33 | 1/10 |
| 144000 | Fuerza bruta | 144000 | 10/10 | 36.5 | 5.20 | 20.00 | 5/10 |
| 144000 | Backtracking | 124706 | 10/10 | 39.5 | 2.20 | 20.00 | 8/10 |
| 144000 | Successive Halving | 31380 | 10/10 | 41.3 | 0.33 | 2.00 | 8/10 |
| 144000 | Coordinate Search | 6285 | 10/10 | 39.9 | 1.73 | 7.33 | 5/10 |
| 144000 | Reparto uniforme | 144000 | 10/10 | 39.5 | 2.20 | 7.33 | 3/10 |
| 576000 | Fuerza bruta | 576000 | 10/10 | 41.7 | 0.00 | 0.00 | 10/10 |
| 576000 | Backtracking | 248517 | 10/10 | 41.7 | 0.00 | 0.00 | 10/10 |
| 576000 | Successive Halving | 31380 | 10/10 | 41.3 | 0.33 | 2.00 | 8/10 |
| 576000 | Coordinate Search | 6285 | 10/10 | 39.9 | 1.73 | 7.33 | 5/10 |
| 576000 | Reparto uniforme | 576000 | 10/10 | 41.7 | 0.00 | 0.00 | 10/10 |


### Una regla, satisfacibles

| B | algoritmo | consultas usadas | con solución | precisión (%) | brecha media | brecha máxima | alcanza el óptimo |
|---|---|---|---|---|---|---|---|
| 1000 | Fuerza bruta | 1000 | 10/10 | 59.3 | 28.60 | 42.67 | 0/10 |
| 1000 | Backtracking | 1000 | 10/10 | 59.3 | 28.60 | 42.67 | 0/10 |
| 1000 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 1000 | Coordinate Search | 1000 | 10/10 | 64.4 | 23.47 | 40.67 | 0/10 |
| 1000 | Reparto uniforme | 1000 | 10/10 | 53.6 | 34.27 | 56.67 | 0/10 |
| 3840 | Fuerza bruta | 3840 | 10/10 | 68.8 | 19.07 | 38.00 | 0/10 |
| 3840 | Backtracking | 3840 | 10/10 | 70.0 | 17.87 | 38.00 | 0/10 |
| 3840 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 3840 | Coordinate Search | 3840 | 10/10 | 84.4 | 3.47 | 8.67 | 4/10 |
| 3840 | Reparto uniforme | 3840 | 10/10 | 54.9 | 32.93 | 44.00 | 0/10 |
| 7680 | Fuerza bruta | 7680 | 10/10 | 71.8 | 16.07 | 34.00 | 1/10 |
| 7680 | Backtracking | 7680 | 10/10 | 74.0 | 13.87 | 34.00 | 1/10 |
| 7680 | Successive Halving | 7680 | 10/10 | 61.5 | 26.40 | 42.67 | 0/10 |
| 7680 | Coordinate Search | 5553 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 7680 | Reparto uniforme | 7680 | 10/10 | 61.5 | 26.40 | 42.67 | 0/10 |
| 15360 | Fuerza bruta | 15360 | 10/10 | 76.1 | 11.73 | 27.33 | 2/10 |
| 15360 | Backtracking | 15360 | 10/10 | 78.3 | 9.60 | 27.33 | 3/10 |
| 15360 | Successive Halving | 15360 | 10/10 | 77.2 | 10.67 | 24.67 | 1/10 |
| 15360 | Coordinate Search | 5610 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 15360 | Reparto uniforme | 15360 | 10/10 | 64.9 | 22.93 | 36.00 | 0/10 |
| 31380 | Fuerza bruta | 31380 | 10/10 | 78.3 | 9.53 | 24.67 | 2/10 |
| 31380 | Backtracking | 29952 | 10/10 | 81.1 | 6.73 | 20.67 | 4/10 |
| 31380 | Successive Halving | 31380 | 10/10 | 87.5 | 0.33 | 1.33 | 7/10 |
| 31380 | Coordinate Search | 5610 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 31380 | Reparto uniforme | 31380 | 10/10 | 78.4 | 9.47 | 24.67 | 1/10 |
| 62760 | Fuerza bruta | 62760 | 10/10 | 80.7 | 7.13 | 20.67 | 3/10 |
| 62760 | Backtracking | 52445 | 10/10 | 84.7 | 3.20 | 14.00 | 7/10 |
| 62760 | Successive Halving | 31380 | 10/10 | 87.5 | 0.33 | 1.33 | 7/10 |
| 62760 | Coordinate Search | 5610 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 62760 | Reparto uniforme | 62760 | 10/10 | 82.7 | 5.20 | 13.33 | 2/10 |
| 144000 | Fuerza bruta | 144000 | 10/10 | 82.6 | 5.27 | 14.00 | 5/10 |
| 144000 | Backtracking | 94353 | 10/10 | 87.7 | 0.13 | 1.33 | 9/10 |
| 144000 | Successive Halving | 31380 | 10/10 | 87.5 | 0.33 | 1.33 | 7/10 |
| 144000 | Coordinate Search | 5610 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 144000 | Reparto uniforme | 144000 | 10/10 | 85.3 | 2.53 | 10.00 | 4/10 |
| 576000 | Fuerza bruta | 576000 | 10/10 | 87.9 | 0.00 | 0.00 | 10/10 |
| 576000 | Backtracking | 103833 | 10/10 | 87.9 | 0.00 | 0.00 | 10/10 |
| 576000 | Successive Halving | 31380 | 10/10 | 87.5 | 0.33 | 1.33 | 7/10 |
| 576000 | Coordinate Search | 5610 | 10/10 | 85.0 | 2.87 | 8.67 | 4/10 |
| 576000 | Reparto uniforme | 576000 | 10/10 | 87.9 | 0.00 | 0.00 | 10/10 |


### 2 a 3 reglas, satisfacibles

| B | algoritmo | consultas usadas | con solución | precisión (%) | brecha media | brecha máxima | alcanza el óptimo |
|---|---|---|---|---|---|---|---|
| 1000 | Fuerza bruta | 1000 | 10/10 | 23.6 | 47.93 | 66.00 | 0/10 |
| 1000 | Backtracking | 1000 | 10/10 | 23.6 | 47.93 | 66.00 | 0/10 |
| 1000 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 1000 | Coordinate Search | 1000 | 10/10 | 29.1 | 42.47 | 65.33 | 0/10 |
| 1000 | Reparto uniforme | 1000 | 10/10 | 28.1 | 43.40 | 69.33 | 0/10 |
| 3840 | Fuerza bruta | 3840 | 10/10 | 35.2 | 36.33 | 58.67 | 0/10 |
| 3840 | Backtracking | 3840 | 10/10 | 36.1 | 35.47 | 58.67 | 0/10 |
| 3840 | Successive Halving | 0 | 0/10 | — | — | — | 0/10 |
| 3840 | Coordinate Search | 3840 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 3840 | Reparto uniforme | 3840 | 10/10 | 27.0 | 44.53 | 68.00 | 0/10 |
| 7680 | Fuerza bruta | 7680 | 10/10 | 40.7 | 30.80 | 57.33 | 1/10 |
| 7680 | Backtracking | 7680 | 10/10 | 41.3 | 30.20 | 57.33 | 1/10 |
| 7680 | Successive Halving | 7680 | 10/10 | 38.5 | 33.00 | 68.00 | 0/10 |
| 7680 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 7680 | Reparto uniforme | 7680 | 10/10 | 38.5 | 33.00 | 68.00 | 0/10 |
| 15360 | Fuerza bruta | 15360 | 10/10 | 49.9 | 21.67 | 45.33 | 2/10 |
| 15360 | Backtracking | 15360 | 10/10 | 52.5 | 19.07 | 45.33 | 3/10 |
| 15360 | Successive Halving | 15360 | 10/10 | 55.5 | 16.07 | 26.67 | 2/10 |
| 15360 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 15360 | Reparto uniforme | 15360 | 10/10 | 48.9 | 22.67 | 46.67 | 1/10 |
| 31380 | Fuerza bruta | 31380 | 10/10 | 53.0 | 18.53 | 41.33 | 2/10 |
| 31380 | Backtracking | 29118 | 10/10 | 55.9 | 15.60 | 40.67 | 3/10 |
| 31380 | Successive Halving | 31380 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 31380 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 31380 | Reparto uniforme | 31380 | 10/10 | 56.4 | 15.13 | 32.00 | 3/10 |
| 62760 | Fuerza bruta | 62760 | 10/10 | 56.7 | 14.87 | 40.67 | 3/10 |
| 62760 | Backtracking | 54222 | 10/10 | 59.9 | 11.60 | 40.67 | 3/10 |
| 62760 | Successive Halving | 31380 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 62760 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 62760 | Reparto uniforme | 62760 | 10/10 | 68.5 | 3.07 | 12.67 | 7/10 |
| 144000 | Fuerza bruta | 144000 | 10/10 | 61.1 | 10.47 | 40.67 | 4/10 |
| 144000 | Backtracking | 107584 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 144000 | Successive Halving | 31380 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 144000 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 144000 | Reparto uniforme | 144000 | 10/10 | 69.4 | 2.13 | 8.67 | 7/10 |
| 576000 | Fuerza bruta | 576000 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 576000 | Backtracking | 145622 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 576000 | Successive Halving | 31380 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |
| 576000 | Coordinate Search | 5355 | 10/10 | 64.3 | 7.27 | 16.67 | 4/10 |
| 576000 | Reparto uniforme | 576000 | 10/10 | 71.5 | 0.00 | 0.00 | 10/10 |


## T7. Halving contra uniforme, semilla por semilla (4 escenarios x 10)

| B | gana Halving | empate | gana uniforme |
|---|---|---|---|
| 1000 | — | — | — |
| 3840 | — | — | — |
| 7680 | 0 | 40 | 0 |
| 15360 | 27 | 9 | 4 |
| 31380 | 34 | 6 | 0 |
| 62760 | 25 | 14 | 1 |
| 144000 | 17 | 21 | 2 |
| 576000 | 0 | 33 | 7 |


## T8. Ablación de la poda (M = 3840, n = 150, B = M·n)

| escenario | variante | casos | consultas | % de M·n | nodos | ramas podadas | hojas cortadas | cotas | comprobaciones | tiempo (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| una_regla | fuerza_bruta | 10 | 576000 | 100.0 | 0 | 0 | 0 | 0 | 0 | 4.713 |
| una_regla | bt_solo_ramas | 10 | 332850 | 57.8 | 2623 | 108 | 0 | 399 | 59790 | 2.537 |
| una_regla | bt_solo_hojas | 10 | 294955 | 51.2 | 4309 | 0 | 3826 | 0 | 0 | 2.077 |
| una_regla | bt_ambas | 10 | 188611 | 32.7 | 2623 | 108 | 2206 | 399 | 59790 | 1.397 |
| multiples_reglas | fuerza_bruta | 10 | 576000 | 100.0 | 0 | 0 | 0 | 0 | 0 | 7.175 |
| multiples_reglas | bt_solo_ramas | 10 | 344550 | 59.8 | 2679 | 82 | 0 | 377 | 56550 | 5.030 |
| multiples_reglas | bt_solo_hojas | 10 | 392778 | 68.2 | 4309 | 0 | 3824 | 0 | 0 | 4.681 |
| multiples_reglas | bt_ambas | 10 | 248517 | 43.1 | 2679 | 82 | 2281 | 377 | 56550 | 2.654 |
| peor_caso | fuerza_bruta | 1 | 576000 | 100.0 | 0 | 0 | 0 | 0 | 0 | 3.191 |
| peor_caso | bt_solo_ramas | 1 | 576000 | 100.0 | 4309 | 0 | 0 | 464 | 69600 | 3.445 |
| peor_caso | bt_solo_hojas | 1 | 576000 | 100.0 | 4309 | 0 | 0 | 0 | 0 | 3.279 |
| peor_caso | bt_ambas | 1 | 576000 | 100.0 | 4309 | 0 | 0 | 464 | 69600 | 3.283 |
