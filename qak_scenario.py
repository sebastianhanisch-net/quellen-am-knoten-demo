"""Szenario: die drei Quellen eines Knotens und die Bedienzeiten.

Jede Quelle liefert N Ankunftszeiten bei gleicher mittlerer Rate lam (gleiche Tagesmenge je Zeit):
  Poisson         Zwischenankunftszeiten exponentiell mit Mittel 1 / lam (Zufall);
  Einzelfahrplan  ein Fahrzeug alle 1 / lam, pünktlich (Pulkgröße m = 1);
  Pulk-Fahrplan   m Fahrzeuge zur selben Zeit alle m / lam, pünktlich.
Fahrpläne beginnen beim ersten Takt (Zeit m / lam). Die Bedienzeiten sind Erlang-k mit Mittel 1 und hängen nur von (Seed, k) ab: bei gleichem Seed
bedient der Knoten für alle Quellen dieselben Bedienzeiten (gemeinsame Zufallszahlen für den Vergleich)."""

import numpy as np

import qak_constants as C
import qak_zufall as z


def gleich(seed: int, zweck: int, n: int, teil: int = 0) -> np.ndarray:
    return z.gleichverteilt(z.strom_zustand(seed, zweck, teil), n)


def expon(seed: int, zweck: int, n: int, mittel: float) -> np.ndarray:
    return -mittel * z.ln(1.0 - gleich(seed, zweck, n))


def bedienzeiten(n: int, k: int, seed: int) -> np.ndarray:
    """Erlang-k mit Mittel 1: Summe von k Exponentiellen mit Mittel 1 / k; Varianz 1 / k."""
    u = gleich(seed, C.Z_BEDIEN, n * k).reshape(n, k)
    return (-(1.0 / k) * z.ln(1.0 - u)).sum(axis=1)


def ankuenfte(quelle: str, lam: float, n: int, seed: int, m: int = 1) -> np.ndarray:
    """Ankunftszeiten (aufsteigend) der Quelle; m wirkt nur beim Pulk-Fahrplan, der Einzelfahrplan ist der Fall m = 1."""
    if quelle == "Poisson":
        return np.cumsum(expon(seed, C.Z_ANKUNFT, n, 1.0 / lam))
    if quelle == "Einzelfahrplan":
        m = 1
    elif quelle != "Pulk-Fahrplan":
        raise ValueError(quelle)
    takt = m / lam
    return (np.arange(n) // m) * takt + takt
