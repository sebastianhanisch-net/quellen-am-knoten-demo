# Ergebnis der Messreihe (Seeds 14000 bis 14039)

Hypothesen und Schwellen standen vorab in `tools/HYPOTHESEN.md`. Zeiten in Bedienzeiten, Mittel ± Standardfehler über 40 Seeds; Läufe mit 6000 Ankünften (Gegenproben: 20000), die ersten 300 werden nicht gewertet.

## Gegenproben des Kerns

| Probe | gemessen | exakt | Abstand in Standardfehlern |
|---|---|---|---|
| O1 M/M/1, ρ = 0.6 | 1.51 ± 0.01 | 1.500 | 1.2 |
| O1 M/M/1, ρ = 0.8 | 4.04 ± 0.04 | 4.000 | 1.0 |
| O1 M/M/2, ρ = 0.6 | 0.57 ± 0.00 | 0.562 | 1.1 |
| O1 M/M/2, ρ = 0.8 | 1.80 ± 0.02 | 1.778 | 1.0 |
| O2 M/E2/1, ρ = 0.6 | 1.14 ± 0.01 | 1.125 | 1.9 |
| O2 M/E2/1, ρ = 0.8 | 3.02 ± 0.03 | 3.000 | 0.5 |
| O2 M/E4/1, ρ = 0.6 | 0.95 ± 0.00 | 0.938 | 1.9 |
| O2 M/E4/1, ρ = 0.8 | 2.53 ± 0.02 | 2.500 | 1.5 |
| O2 M/E16/1, ρ = 0.6 | 0.80 ± 0.00 | 0.797 | 1.8 |
| O2 M/E16/1, ρ = 0.8 | 2.16 ± 0.02 | 2.125 | 1.8 |
| O3 M/D/1, ρ = 0.5 | 0.50 ± 0.00 | 0.500 | 1.3 |
| O3 M/D/1, ρ = 0.8 | 2.02 ± 0.01 | 2.000 | 1.1 |

## Kurve Wartezeit gegen Pulkgröße (c = 2, Erlang-2-Bedienung)

Spalte `m*` = kleinste Pulkgröße, die mindestens 2 Standardfehler über Poisson liegt.

| ρ | Poisson | m = 1 | m = 2 | m = 3 | m = 4 | m = 5 | m = 6 | m = 8 | m = 10 | m = 12 | m = 16 | m* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.26 ± 0.00 | 0.02 ± 0.00 | 0.05 ± 0.00 | 0.23 ± 0.00 | 0.45 ± 0.00 | 0.68 ± 0.00 | 0.92 ± 0.00 | 1.41 ± 0.00 | 1.90 ± 0.00 | 2.40 ± 0.00 | 3.39 ± 0.01 | 4 |
| 0.6 | 0.44 ± 0.01 | 0.05 ± 0.00 | 0.10 ± 0.00 | 0.28 ± 0.00 | 0.48 ± 0.00 | 0.71 ± 0.00 | 0.94 ± 0.00 | 1.42 ± 0.00 | 1.90 ± 0.00 | 2.40 ± 0.00 | 3.39 ± 0.01 | 4 |
| 0.7 | 0.74 ± 0.01 | 0.13 ± 0.00 | 0.19 ± 0.00 | 0.37 ± 0.00 | 0.56 ± 0.00 | 0.78 ± 0.00 | 1.00 ± 0.00 | 1.46 ± 0.00 | 1.94 ± 0.00 | 2.43 ± 0.00 | 3.40 ± 0.01 | 5 |
| 0.8 | 1.34 ± 0.02 | 0.31 ± 0.01 | 0.39 ± 0.01 | 0.55 ± 0.01 | 0.74 ± 0.01 | 0.95 ± 0.01 | 1.16 ± 0.01 | 1.61 ± 0.01 | 2.07 ± 0.01 | 2.54 ± 0.01 | 3.49 ± 0.01 | 8 |
| 0.9 | 3.09 ± 0.08 | 0.91 ± 0.02 | 1.00 ± 0.02 | 1.15 ± 0.02 | 1.34 ± 0.02 | 1.54 ± 0.02 | 1.74 ± 0.02 | 2.16 ± 0.02 | 2.61 ± 0.02 | 3.06 ± 0.02 | 3.97 ± 0.03 | 16 |

## Bedienstreuung und Bedienerzahl (ρ = 0,8)

| Fall | Poisson | m = 1 | m = 2 | m = 3 | m = 4 | m = 5 | m = 6 | m = 8 | m = 10 | m = 12 | m = 16 | m* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c = 2, k = 1 | 1.80 ± 0.04 | 0.71 ± 0.01 | 0.79 ± 0.02 | 0.92 ± 0.01 | 1.09 ± 0.01 | 1.26 ± 0.02 | 1.46 ± 0.02 | 1.87 ± 0.02 | 2.30 ± 0.02 | 2.74 ± 0.02 | 3.64 ± 0.02 | 10 |
| c = 2, k = 2 | 1.34 ± 0.02 | 0.31 ± 0.01 | 0.39 ± 0.01 | 0.55 ± 0.01 | 0.74 ± 0.01 | 0.95 ± 0.01 | 1.16 ± 0.01 | 1.61 ± 0.01 | 2.07 ± 0.01 | 2.54 ± 0.01 | 3.49 ± 0.01 | 8 |
| c = 2, k = 4 | 1.14 ± 0.02 | 0.14 ± 0.00 | 0.21 ± 0.00 | 0.41 ± 0.00 | 0.61 ± 0.00 | 0.83 ± 0.00 | 1.06 ± 0.00 | 1.53 ± 0.00 | 2.00 ± 0.00 | 2.49 ± 0.00 | 3.47 ± 0.00 | 8 |
| c = 2, k = 16 | 0.98 ± 0.02 | 0.03 ± 0.00 | 0.04 ± 0.00 | 0.35 ± 0.00 | 0.52 ± 0.00 | 0.78 ± 0.00 | 1.01 ± 0.00 | 1.50 ± 0.00 | 2.00 ± 0.00 | 2.49 ± 0.00 | 3.50 ± 0.00 | 8 |
| c = 1, k = 2 | 2.99 ± 0.04 | 0.75 ± 0.01 | 1.13 ± 0.01 | 1.55 ± 0.01 | 1.98 ± 0.01 | 2.43 ± 0.01 | 2.89 ± 0.01 | 3.82 ± 0.01 | 4.77 ± 0.01 | 5.73 ± 0.01 | 7.66 ± 0.02 | 8 |
| c = 2, k = 2 | 1.34 ± 0.02 | 0.31 ± 0.01 | 0.39 ± 0.01 | 0.55 ± 0.01 | 0.74 ± 0.01 | 0.95 ± 0.01 | 1.16 ± 0.01 | 1.61 ± 0.01 | 2.07 ± 0.01 | 2.54 ± 0.01 | 3.49 ± 0.01 | 8 |
| c = 4, k = 2 | 0.57 ± 0.01 | 0.12 ± 0.00 | 0.14 ± 0.00 | 0.17 ± 0.00 | 0.23 ± 0.00 | 0.30 ± 0.00 | 0.39 ± 0.00 | 0.58 ± 0.00 | 0.79 ± 0.00 | 1.00 ± 0.00 | 1.46 ± 0.00 | 10 |

## Allen-Cunneen als Näherung mit Abstand (c = 2, Erlang-2-Bedienung)

Abstand = (Formel − Messung) / Messung.

| ρ | Quelle | ca² | Messung | Allen-Cunneen | Abstand |
|---|---|---|---|---|---|
| 0.6 | Poisson | 1 | 0.44 ± 0.01 | 0.422 | -3.5 % |
| 0.6 | Einzelfahrplan | 0 | 0.05 ± 0.00 | 0.141 | +159.0 % |
| 0.6 | Pulk-Fahrplan m = 8 | 7 | 1.42 ± 0.00 | 2.109 | +48.9 % |
| 0.8 | Poisson | 1 | 1.34 ± 0.02 | 1.333 | -0.6 % |
| 0.8 | Einzelfahrplan | 0 | 0.31 ± 0.01 | 0.444 | +41.5 % |
| 0.8 | Pulk-Fahrplan m = 8 | 7 | 1.61 ± 0.01 | 6.667 | +315.3 % |
| 0.9 | Poisson | 1 | 3.09 ± 0.08 | 3.197 | +3.5 % |
| 0.9 | Einzelfahrplan | 0 | 0.91 ± 0.02 | 1.066 | +17.4 % |
| 0.9 | Pulk-Fahrplan m = 8 | 7 | 2.16 ± 0.02 | 15.987 | +640.5 % |

## Urteile gegen die vorab festgelegten Hypothesen

| Hypothese | Urteil | Zahl |
|---|---|---|
| O1–O3 | bestätigt | M/M/c (Erlang C), M/E_k/1 (Pollaczek-Chintschin) und M/D/1 innerhalb 3 Standardfehler |
| H1a | bestätigt | Einzelfahrplan unter der Hälfte von Poisson bei ρ = 0,6, 0,8, 0,9 |
| H1b | bestätigt | Pulk 8: länger als Poisson bei 0,6 und 0,8, kürzer bei 0,9 |
| H1c | bestätigt | m* nicht fallend über ρ: 4, 4, 5, 8, 16 |
| H1d | bestätigt | m* bei ρ = 0,9 größer als 8 |
| H1e | bestätigt | m* = 4, 4, 5, 8, 16 (erwartet 4, 4, 5, 8, 16) |
| H1f | bestätigt | Wartezeit des Pulk-Fahrplans nicht fallend in m (jeder Schritt höchstens 2 Standardfehler unter dem Vorgänger) bei allen fünf ρ |
| H-K | bestätigt | m* über k = 1, 2, 4, 16 nicht wachsend: 10, 8, 8, 8 |
| H-C | bestätigt | m* über c = 1, 2, 4 nicht fallend: 8, 8, 10 |
| H-AC1 | bestätigt | Poisson: Abstand -3.5 %, -0.6 %, +3.5 % |
| H-AC2 | **widerlegt** | Einzelfahrplan: Abstand +159.0 %, +41.5 %, +17.4 % |
| H-AC3 | bestätigt | Pulk m = 8: Abstand +48.9 %, +315.3 %, +640.5 % |
