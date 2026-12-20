# Vorab festgelegte Hypothesen der Messreihe dieser Demo (geschrieben 2026-12-20 VOR dem Lauf von `tools/messreihe.py`)

Messaufbau: Kern dieser Demo (`qak_*.py`, Zufall SplitMix64 aus `qak_zufall.py`), **frische Seeds 14000 bis 14039** (40 Seeds), Knoten mit Erlang-2-Bedienzeit (Mittel 1) und c = 2,
sofern nicht anders genannt, offene Läufe mit 6000 Ankünften (die ersten 300 werden nicht gewertet), Zeiten in Bedienzeiten. Quelle der Erwartung ist die Planungsmessung
`netz-planung/ERGEBNIS-MESSUNG-PLAN.md` (Seeds 13000 bis 13039, anderer Aufbau: `numpy`-Arrays des Messkerns); **Vorwissen aus dieser Messung ist vorhanden**, die Hypothesen sind also
nicht blind, aber die Schwellen stehen fest, bevor die neue Reihe läuft. Ein Ergebnis zählt als **bestätigt**, wenn die Bedingung mit den Zahlen des Laufs erfüllt ist, sonst als
**widerlegt**; nichts wird nachträglich verschoben.

Definition m\*: kleinste Pulkgröße m aus {1, 2, 3, 4, 5, 6, 8, 10, 12, 16}, deren mittlere Wartezeit mindestens 2 Standardfehler über der von Poisson liegt
(Standardfehler der Differenz = Wurzel aus der Summe der Quadrate beider Standardfehler, Standardfehler = Standardabweichung der Seed-Mittel / √40).

## Gegenproben des Kerns (müssen vor allem anderen bestehen)

* **O1** M/M/1 (k = 1, c = 1) und M/M/2 (k = 1, c = 2) bei ρ = 0,6 und 0,8, Poisson-Quelle, 20000 Ankünfte je Lauf: gemessene Wartezeit gleich Pollaczek-Chintschin bzw. Erlang C innerhalb 3 Standardfehler.
* **O2** M/G/1 mit Erlang-k-Bedienung (c = 1, k = 2, 4, 16, ρ = 0,6 und 0,8): gleich Pollaczek-Chintschin, Wq = ρ (1 + 1/k) / (2 (1 − ρ)), innerhalb 3 Standardfehler.
* **O3** M/D/1 (feste Bedienzeit 1, c = 1, ρ = 0,5 und 0,8): gleich ρ / (2 (1 − ρ)) innerhalb 3 Standardfehler.

## Hypothesen zur Kurve „Wartezeit gegen Pulkgröße“ (c = 2, k = 2)

* **H1a** Der Einzelfahrplan (m = 1) wartet bei ρ ∈ {0,6; 0,8; 0,9} jeweils weniger als die Hälfte der Poisson-Wartezeit.
* **H1b** Der Pulk-Fahrplan m = 8 wartet bei ρ = 0,6 und 0,8 länger als Poisson (Unterschied mindestens 2 Standardfehler), bei ρ = 0,9 kürzer (ebenso).
* **H1c** m\* ist über ρ ∈ {0,5; 0,6; 0,7; 0,8; 0,9} nicht fallend.
* **H1d** Bei ρ = 0,9 ist m\* größer als 8 (oder bis 16 nicht vorhanden).
* **H1e** m\* über ρ = 0,5 / 0,6 / 0,7 / 0,8 / 0,9 ist genau 4, 4, 5, 8, 16 (Wert der Planungsmessung; abweichende Werte werden berichtet, nicht angepasst).
* **H1f** Die Wartezeit des Pulk-Fahrplans ist in m nicht fallend (jeder Schritt höchstens 2 Standardfehler unter dem Vorgänger) bei jedem ρ der fünf.

## Hypothesen zur Abhängigkeit von Bedienstreuung und Bedienerzahl (ρ = 0,8; P1-E1)

* **H-K** m\* bei Erlang-16-Bedienung (c = 2) ist höchstens so groß wie bei exponentieller Bedienung (k = 1); m\*(k) ist über k ∈ {1, 2, 4, 16} nicht wachsend.
* **H-C** m\* ist über c ∈ {1, 2, 4} (k = 2) nicht fallend.

## Hypothesen zu Allen-Cunneen als Näherung mit Abstand (P1-E2; Wq ≈ Wq(M/M/c) · (ca² + cs²) / 2, cs² = 1/k, ca² = Varianzzahl der Zwischenankunftszeiten: Poisson 1, Einzelfahrplan 0, Pulk-Fahrplan m − 1)

Abstand = (Formel − Messung) / Messung, c = 2, k = 2.

* **H-AC1** Für Poisson ist der Betrag des Abstands bei ρ = 0,6, 0,8 und 0,9 jeweils höchstens 5 % (Planungsmessung: −3,1 / −1,3 / −3,2 %).
* **H-AC2** Für den Einzelfahrplan ist der Abstand bei ρ = 0,6, 0,8 und 0,9 jeweils positiv und größer als 25 %.
* **H-AC3** Für den Pulk-Fahrplan m = 8 ist der Abstand bei ρ = 0,6, 0,8 und 0,9 jeweils positiv, und bei ρ = 0,8 und 0,9 größer als 100 %.

## Nicht in dieser Messreihe

* Verspätung (Stück 2), Flotten (Stück 3), zwei Quellen (Stück 5): eigene Stücke mit eigenen Messreihen. Flotten werden hier nicht gebraucht.
* Gestaffelte Pulks (Fahrzeuge eines Pulks mit Abstand): bewusst nicht umgesetzt (P1-E5).
