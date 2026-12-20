"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Alle Anlagenwerte sind angenommen: Der Knoten ist ein Modell (c gleiche Bediener, Reihenfolge der Ankunft, Erlang-k-Bedienzeit mit Mittel 1),
nichts ist an einer Anlage gemessen. Alle Zeiten stehen in Bedienzeiten; die Minutenangabe rechnet sie nur um."""

# --- Regler ---------------------------------------------------------------------------------------------------------------------------------
RHO_MIN, RHO_MAX, DEFAULT_RHO = 0.5, 0.95, 0.8       # Last je Bediener: Ankunftsrate / (c * Bedienrate)
C_MIN, C_MAX, DEFAULT_C = 1, 4, 2                    # Zahl der Bediener
K_CHOICES, DEFAULT_K = (1, 2, 4, 16), 2              # Erlang-k der Bedienzeit: k = 1 exponentiell, k = 16 fast fest
M_MIN, M_MAX, DEFAULT_M = 1, 16, 8                   # Pulkgröße des Pulk-Fahrplans: m Fahrzeuge zur selben Zeit
MIN_MIN, MIN_MAX, DEFAULT_MIN = 1, 30, 10            # Bedienzeit in Minuten, nur für die Umrechnung der Anzeige
QUELLEN = ("Poisson", "Einzelfahrplan", "Pulk-Fahrplan")
DEFAULT_QUELLE = QUELLEN[2]
SEED_MAX, DEFAULT_SEED = 999999, 14000

# --- Messaufbau (Live-Lauf und vorgerechnete Tabelle) ----------------------------------------------------------------------------------------
N_ANK = 6000                                         # Ankünfte je Lauf
WARM = 300                                           # die ersten 300 Ankünfte werden nicht gewertet (Einschwingen)
MESS_SEEDS = tuple(range(14000, 14040))              # 40 frische Seeds der vorgerechneten Tabelle (Stück 1 der Netz-Linie)
LIVE_SEEDS = 5                                       # der Live-Lauf rechnet Seed, Seed + 1, ..., Seed + 4 (beim Standard-Seed die ersten 5 der 40)
M_GRID = (1, 2, 3, 4, 5, 6, 8, 10, 12, 16)           # Pulkgrößen der Kurve und der Bestimmung von m*
RHO_TABELLE = (0.5, 0.6, 0.7, 0.8, 0.9)
Z_SCHWELLE = 2.0                                     # m* = kleinste Pulkgröße mit Wartezeit über Poisson um mindestens 2 Standardfehler
ZEITFENSTER = 30.0                                   # Länge des Zeitstrahls in Bedienzeiten

# --- Zufallsströme (Seed, Zweck, Teil) ------------------------------------------------------------------------------------------------------
Z_ANKUNFT, Z_BEDIEN = 1, 2

# --- Farben ---------------------------------------------------------------------------------------------------------------------------------
COLOR_QUELLE = {"Poisson": "#8c8c8c", "Einzelfahrplan": "#2F6B65", "Pulk-Fahrplan": "#c0504d"}
COLOR_LINE = "#4c78a8"

PRESETS = {
    "Standardfall (Voreinstellung)": {},
    "Niedrige Last (ρ = 0,5)": {"rho": 0.5, "m": 4},
    "Hohe Last: der Pulk gewinnt noch (ρ = 0,9)": {"rho": 0.9, "m": 8},
    "Ein Bediener, exponentielle Bedienung": {"c": 1, "k": 1},
    "Fast feste Bedienzeit (k = 16)": {"k": 16},
}
PRESET_HELP = {
    "Standardfall (Voreinstellung)": "ρ = 0,8, 2 Bediener, Erlang-2-Bedienung, Pulk von 8: der Pulk-Fahrplan wartet länger als Zufall.",
    "Niedrige Last (ρ = 0,5)": "Bei halber Auslastung schadet schon ein Pulk von 4 mehr als der Zufall.",
    "Hohe Last: der Pulk gewinnt noch (ρ = 0,9)": "Bei ρ = 0,9 wartet Zufall länger als ein Pulk von 8: die Reihenfolge dreht sich.",
    "Ein Bediener, exponentielle Bedienung": "M/M/1: Hier kennt die Formel die Wartezeit der Zufalls-Quelle genau (ρ / (1 − ρ) = 4 Bedienzeiten bei ρ = 0,8).",
    "Fast feste Bedienzeit (k = 16)": "Wenig Streuung in der Bedienung: Der Zufall wartet kürzer als bei k = 2, der Pulk von 8 ändert sich um weniger als 10 %.",
}
