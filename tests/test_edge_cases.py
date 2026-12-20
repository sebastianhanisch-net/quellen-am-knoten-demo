"""Randfälle: n = 1, n = 2, Gleichstände (Pulks), Pulk größer als die Zahl der Ankünfte, Ränder der Regler."""

import numpy as np

import qak_algorithm as A
import qak_constants as C
import qak_evaluation as E
import qak_scenario as S


def test_ein_fahrzeug_wartet_nie():
    assert list(A.knoten(np.array([3.0]), np.array([5.0]), 1)) == [0.0]


def test_zwei_fahrzeuge_zugleich_ein_bediener_der_zweite_wartet_die_bedienzeit_des_ersten():
    assert list(A.knoten(np.array([1.0, 1.0]), np.array([2.5, 1.0]), 1)) == [0.0, 2.5]


def test_zwei_fahrzeuge_zugleich_zwei_bediener_warten_nicht():
    assert list(A.knoten(np.array([1.0, 1.0]), np.array([2.5, 1.0]), 2)) == [0.0, 0.0]


def test_pulk_groesser_als_zahl_der_ankuenfte_kommt_ganz_zugleich():
    a = S.ankuenfte("Pulk-Fahrplan", 1.0, 5, 0, m=16)
    assert list(a) == [16.0] * 5


def test_pulk_1_ist_der_einzelfahrplan():
    assert np.array_equal(S.ankuenfte("Pulk-Fahrplan", 1.3, 100, 0, m=1), S.ankuenfte("Einzelfahrplan", 1.3, 100, 0))


def test_einzelfahrplan_ignoriert_die_pulkgroesse():
    assert np.array_equal(S.ankuenfte("Einzelfahrplan", 1.3, 100, 0, m=9), S.ankuenfte("Einzelfahrplan", 1.3, 100, 0, m=1))


def test_regler_ränder_laufen_durch():
    for rho in (C.RHO_MIN, C.RHO_MAX):
        for c in (C.C_MIN, C.C_MAX):
            for m in (C.M_MIN, C.M_MAX):
                for q in C.QUELLEN:
                    _, w = A.lauf(q, rho, c, 16, m, 14000, n=600)
                    assert np.all(w >= 0) and np.isfinite(w).all()


def test_messung_mit_einem_seed_hat_standardfehler_0():
    r = E.messung("Poisson", 0.5, 1, 1, 1, (14000,), n=800, warm=50)
    assert r["se"] == 0.0 and r["n_seeds"] == 1


def test_m_stern_ohne_treffer_ist_none():
    po = {"mittel": 1.0, "se": 0.1}
    assert E.m_stern([{"m": 1, "mittel": 0.5, "se": 0.1}, {"m": 2, "mittel": 1.1, "se": 0.1}], po) is None


def test_abstand_ohne_messwert_ist_none():
    assert E.abstand_prozent(1.0, 0.0) is None
