"""Orakel für den Knoten (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK §2 „Warteschlangen“): jeder Test rechnet auf einem anderen Weg als der Kern.

1. Zweitsimulation mit Ereignisliste und Schlange (`oracle_ereignisliste.py`) gegen den Freizeit-Kern: bitgleiche Wartezeiten, auch bei Pulks (gleiche Ankunftszeiten).
2. Exakte Lösung der Markow-Kette (Zustandsgleichungen, nicht die Erlang-C-Formel) für M/M/1 und M/M/c gegen Formel und Simulation.
3. Pollaczek-Chintschin (M/E_k/1) und M/D/1 gegen die Simulation innerhalb von 3 Standardfehlern.
Der Messbericht mit 40 Seeds steht in `tools/ERGEBNIS.md`; hier sind es 20 Seeds mit kürzeren Läufen."""

import numpy as np
import pytest
from oracle_ereignisliste import ereignisliste

import qak_algorithm as A
import qak_evaluation as E
import qak_scenario as S
import qak_theorie as T


def test_zweitsimulation_bitgleich_auf_zufallsinstanzen_mit_pulks_und_gleichstaenden():
    rng = np.random.default_rng(5)
    for i in range(200):
        n = int(rng.integers(1, 80))
        c = int(rng.integers(1, 5))
        m = int(rng.integers(1, 9))
        quelle = ("Poisson", "Einzelfahrplan", "Pulk-Fahrplan")[i % 3]
        lam = float(rng.uniform(0.3, 3.0))
        a = S.ankuenfte(quelle, lam, n, i, m)
        s = S.bedienzeiten(n, int(rng.choice([1, 2, 4, 16])), 1000 + i)
        assert A.knoten(a, s, c).tolist() == ereignisliste(a, s, c), (quelle, n, c, m)


def test_zweitsimulation_bitgleich_bei_ganzzahligen_gleichstaenden():
    """Ganzzahlige Zeiten erzwingen Gleichstände zwischen Ankunft und Abgang und zwischen Abgängen."""
    rng = np.random.default_rng(11)
    for _ in range(200):
        n = int(rng.integers(1, 40))
        a = np.sort(rng.integers(0, 12, size=n)).astype(float)
        s = rng.integers(1, 4, size=n).astype(float)
        c = int(rng.integers(1, 4))
        assert A.knoten(a, s, c).tolist() == ereignisliste(a, s, c)


def _markow_wq(lam: float, c: int, mu: float = 1.0, n_max: int = 600) -> float:
    """Mittlere Wartezeit im M/M/c aus der stationären Verteilung der Geburts-Sterbe-Kette (abgeschnitten bei n_max), mit Little: Wq = Lq / lam."""
    p = [1.0]
    for n in range(n_max):
        p.append(p[-1] * lam / (min(n + 1, c) * mu))
    z = sum(p)
    lq = sum(max(n - c, 0) * x for n, x in enumerate(p)) / z
    return lq / lam


@pytest.mark.parametrize("c", [1, 2, 3, 4])
@pytest.mark.parametrize("rho", [0.5, 0.8, 0.95])
def test_erlang_c_gleich_markow_kette(c, rho):
    assert T.erlang_c_wq(rho * c, c) == pytest.approx(_markow_wq(rho * c, c, n_max=4000), rel=1e-6)


def _sim(quelle, rho, c, k, n, seeds, m=1, deterministisch=False):
    w = []
    for s in seeds:
        a = S.ankuenfte(quelle, rho * c, n, s, m)
        sv = np.ones(n) if deterministisch else S.bedienzeiten(n, k, s)
        w.append(A.knoten(a, sv, c)[300:].mean())
    return E.mittel_se(w)


SEEDS = tuple(range(14000, 14020))


@pytest.mark.parametrize("c,rho", [(1, 0.6), (1, 0.8), (2, 0.6), (2, 0.8)])
def test_poisson_exponentiell_gegen_markow_kette_innerhalb_3_standardfehlern(c, rho):
    mw, se = _sim("Poisson", rho, c, 1, 20000, SEEDS)
    assert abs(mw - _markow_wq(rho * c, c)) <= 3 * se


@pytest.mark.parametrize("k", [2, 4, 16])
@pytest.mark.parametrize("rho", [0.6, 0.8])
def test_pollaczek_chintschin_gegen_simulation_c1(k, rho):
    mw, se = _sim("Poisson", rho, 1, k, 20000, SEEDS)
    assert abs(mw - T.pk_wq(rho, k)) <= 3 * se


@pytest.mark.parametrize("rho", [0.5, 0.8])
def test_md1_gegen_simulation(rho):
    mw, se = _sim("Poisson", rho, 1, 1, 20000, SEEDS, deterministisch=True)
    assert abs(mw - T.md1_wq(rho)) <= 3 * se


def test_einzelfahrplan_mit_fester_bedienzeit_und_last_unter_1_wartet_nie():
    """D/D/1: Abstand 1/λ ≥ Bedienzeit 1, kein Warten (nachgerechnet, keine Simulation nötig)."""
    a = S.ankuenfte("Einzelfahrplan", 0.8, 300, 0)
    assert A.knoten(a, np.ones(300), 1).max() == 0.0


def test_pulk_m_bei_fester_bedienzeit_und_einem_bediener_wartet_im_mittel_m_minus_1_halbe():
    """Pulk m alle m/λ mit λ = ρ < 1 und feste Bedienzeit 1: Wartezeiten 0, 1, ..., m - 1 je Pulk (der Pulk ist vor dem nächsten abgearbeitet), Mittel (m - 1) / 2."""
    for m in (2, 3, 5, 8):
        a = S.ankuenfte("Pulk-Fahrplan", 0.9, 40 * m, 0, m)
        assert A.knoten(a, np.ones(40 * m), 1).mean() == pytest.approx((m - 1) / 2)
