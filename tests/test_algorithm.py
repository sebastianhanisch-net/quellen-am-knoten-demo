"""Der Kern gegen Handrechnung: Mini-Instanzen mit Bedienzeit 1 (Mittel der Wartezeit von Hand ausgerechnet), Quellen und Bedienzeiten."""

import numpy as np
import pytest

import qak_algorithm as A
import qak_constants as C
import qak_scenario as S
import qak_theorie as T


def test_einzelfahrplan_alle_2_bei_bedienzeit_1_wartet_nie():
    """c = 1, Fahrzeug alle 2, Bedienzeit 1 (ρ = 0,5): jedes ist fertig, bevor das nächste kommt: Mittel 0."""
    a = S.ankuenfte("Einzelfahrplan", 0.5, 6, 0)
    assert list(a) == [2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
    assert list(A.knoten(a, np.ones(6), 1)) == [0.0] * 6


def test_pulk_2_alle_4_wartet_im_mittel_0_5():
    """c = 1, Pulk 2 alle 4 (ρ = 0,5), Bedienzeit 1: in jedem Pulk wartet der erste 0, der zweite 1; Mittel 0,5 (wie M/D/1 bei ρ = 0,5)."""
    a = S.ankuenfte("Pulk-Fahrplan", 0.5, 6, 0, m=2)
    assert list(a) == [4.0, 4.0, 8.0, 8.0, 12.0, 12.0]
    w = A.knoten(a, np.ones(6), 1)
    assert list(w) == [0.0, 1.0, 0.0, 1.0, 0.0, 1.0]
    assert w.mean() == 0.5 == T.md1_wq(0.5)  # M/D/1 bei ρ = 0,5: ρ / (2 (1 - ρ)) = 0,5


def test_pulk_3_alle_6_wartet_im_mittel_1():
    """c = 1, Pulk 3 alle 6 (ρ = 0,5): 0, 1, 2 je Pulk, Mittel 1,0; mehr als der Zufall (M/D/1: 0,5)."""
    a = S.ankuenfte("Pulk-Fahrplan", 0.5, 6, 0, m=3)
    assert list(a) == [6.0, 6.0, 6.0, 12.0, 12.0, 12.0]
    w = A.knoten(a, np.ones(6), 1)
    assert list(w) == [0.0, 1.0, 2.0, 0.0, 1.0, 2.0]
    assert w.mean() == 1.0


def test_zwei_bediener_von_hand():
    """c = 2, drei Fahrzeuge zur Zeit 0 mit Bedienzeiten 3, 1, 1: die ersten zwei starten sofort; der Bediener mit Bedienzeit 1 ist bei 1 frei, das dritte Fahrzeug wartet 1."""
    w = A.knoten(np.array([0.0, 0.0, 0.0]), np.array([3.0, 1.0, 1.0]), 2)
    assert list(w) == [0.0, 0.0, 1.0]


def test_ankunft_genau_bei_abgang_wartet_nicht():
    assert list(A.knoten(np.array([0.0, 1.0]), np.array([1.0, 1.0]), 1)) == [0.0, 0.0]


def test_poisson_rate_und_bedienzeit_statistik():
    a = S.ankuenfte("Poisson", 1.6, 40000, 3)
    assert np.all(np.diff(a) > 0)
    assert abs(np.diff(a).mean() - 1 / 1.6) < 0.02
    for k in C.K_CHOICES:
        s = S.bedienzeiten(40000, k, 3)
        assert abs(s.mean() - 1.0) < 0.02
        assert abs(s.var() - 1.0 / k) < 0.03 / k + 0.01


def test_fahrplan_hat_dieselbe_mittlere_rate_wie_poisson():
    for q, m in (("Einzelfahrplan", 1), ("Pulk-Fahrplan", 8)):
        a = S.ankuenfte(q, 1.6, 6000, 0, m)
        assert a[-1] / 6000 == pytest.approx(1 / 1.6, rel=0.01)


def test_unbekannte_quelle_wird_abgelehnt():
    with pytest.raises(ValueError):
        S.ankuenfte("Zug", 1.0, 5, 0)


def test_lauf_ist_knoten_ueber_ankuenften_und_bedienzeiten():
    a, w = A.lauf("Pulk-Fahrplan", 0.8, 2, 2, 4, 7, n=500)
    assert np.array_equal(w, A.knoten(S.ankuenfte("Pulk-Fahrplan", 1.6, 500, 7, 4), S.bedienzeiten(500, 2, 7), 2))
    assert len(a) == len(w) == 500
