"""Formeln für die Wartezeit in der Schlange (Mittel in Bedienzeiten; Bedienrate je Bediener 1, Bedienzeit-Varianz 1 / k bei Erlang-k).

Exakt (Poisson-Quelle): Erlang C für M/M/c; Pollaczek-Chintschin für M/G/1 (c = 1) mit beliebiger Bedienzeit.
Näherung: Allen-Cunneen, Wq ≈ Wq(M/M/c) * (ca² + cs²) / 2, mit ca² der Varianzzahl der Zwischenankunftszeiten und cs² der der Bedienzeit.
Die Form mit ca² ist Gleichung (2.14) bei Whitt, Approximations for the GI/G/m queue (1993), für unabhängige, gleich verteilte Zwischenankunftszeiten; auf die Fahrpläne wird sie hier mechanisch angewandt, um ihren Abstand zur Messung zu zeigen."""

from math import factorial


def erlang_c_wq(lam: float, c: int, mu: float = 1.0) -> float:
    """Mittlere Wartezeit in der Schlange im M/M/c: C(c, a) / (c mu - lam) mit der Erlang-C-Wahrscheinlichkeit C, a = lam / mu."""
    a = lam / mu
    rho = a / c
    if rho >= 1:
        raise ValueError("Last >= 1: keine stationäre Wartezeit")
    kopf = sum(a ** j / factorial(j) for j in range(c))
    letzter = a ** c / factorial(c) / (1.0 - rho)
    return letzter / (kopf + letzter) / (c * mu - lam)


def pk_wq(rho: float, k: int) -> float:
    """Pollaczek-Chintschin für c = 1 mit Erlang-k-Bedienung (Mittel 1, Varianz 1 / k): rho (1 + 1 / k) / (2 (1 - rho))."""
    return rho * (1.0 + 1.0 / k) / (2.0 * (1.0 - rho))


def exakt_poisson(rho: float, c: int, k: int) -> float | None:
    """Exakte mittlere Wartezeit der Poisson-Quelle, soweit eine geschlossene Formel im Programm steht: c = 1 (P-K) oder k = 1 (Erlang C); sonst None."""
    if c == 1:
        return pk_wq(rho, k)
    if k == 1:
        return erlang_c_wq(rho * c, c)
    return None


def allen_cunneen(rho: float, c: int, k: int, ca2: float) -> float:
    """Näherung Wq ≈ Wq(M/M/c) * (ca2 + 1 / k) / 2."""
    return erlang_c_wq(rho * c, c) * (ca2 + 1.0 / k) / 2.0


def ca2(quelle: str, m: int) -> float:
    """Varianzzahl der Zwischenankunftszeiten: Poisson 1; Einzelfahrplan 0; Pulk-Fahrplan m - 1 (m - 1 Abstände 0 und einer m / lam: Varianz (m - 1) / lam²)."""
    if quelle == "Poisson":
        return 1.0
    if quelle == "Einzelfahrplan":
        return 0.0
    return float(m - 1)


def md1_wq(rho: float) -> float:
    """M/D/1 (feste Bedienzeit 1, ein Bediener): rho / (2 (1 - rho)); gleich pk_wq(rho, k) für k gegen unendlich."""
    return rho / (2.0 * (1.0 - rho))
