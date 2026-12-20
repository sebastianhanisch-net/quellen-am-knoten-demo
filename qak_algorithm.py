"""Der Knoten: c gleiche Bediener, eine Schlange, Reihenfolge der Ankunft (FIFO), unendlicher Warteraum, keine Blockierung.

Verfahren: Jeder Bediener hat eine Zeit, ab der er frei ist. Ein ankommendes Fahrzeug nimmt den Bediener, der zuerst frei wird; es beginnt
zur späteren der beiden Zeiten (Ankunft, Bediener frei). Das ist die Rechnung des Kiefer-Wolfowitz-Vektors; ohne Ereignisliste und ohne Zufall im Knoten."""

import heapq

import numpy as np

import qak_constants as C
import qak_scenario as S


def knoten(ankuenfte, bedienzeiten, c: int) -> np.ndarray:
    """Wartezeiten (Beginn minus Ankunft) in der Reihenfolge der Ankunft; `ankuenfte` aufsteigend."""
    frei = [0.0] * c
    w = []
    for a, s in zip(np.asarray(ankuenfte).tolist(), np.asarray(bedienzeiten).tolist()):
        f = frei[0]
        start = a if a > f else f
        w.append(start - a)
        heapq.heapreplace(frei, start + s)
    return np.array(w)


def lauf(quelle: str, rho: float, c: int, k: int, m: int, seed: int, n: int = C.N_ANK) -> tuple[np.ndarray, np.ndarray]:
    """Ein Lauf: (Ankunftszeiten, Wartezeiten). Die Rate ist lam = rho * c, die Bedienzeit hat Mittel 1."""
    a = S.ankuenfte(quelle, rho * c, n, seed, m)
    return a, knoten(a, S.bedienzeiten(n, k, seed), c)
