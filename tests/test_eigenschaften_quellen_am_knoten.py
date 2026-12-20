"""Eigenschaftstests (ORACLE-PLAYBOOK §5.2, Verfahrenstyp Simulationen): Aussagen, die ohne das richtige Ergebnis gelten müssen.

Jede Eigenschaft steht mit ihrer Voraussetzung da. Zweig-Test: jede Quelle weicht auf mindestens einer Instanz von jeder anderen ab."""

import numpy as np
import pytest

import qak_algorithm as A
import qak_constants as C
import qak_evaluation as E
import qak_scenario as S

SEEDS = tuple(range(14000, 14012))


def test_wartezeit_nie_negativ_und_endlich():
    rng = np.random.default_rng(1)
    for i in range(60):
        q = C.QUELLEN[i % 3]
        _, w = A.lauf(q, float(rng.uniform(0.5, 0.95)), int(rng.integers(1, 5)), int(rng.choice(C.K_CHOICES)), int(rng.integers(1, 17)), i, n=400)
        assert np.all(w >= 0) and np.isfinite(w).all()


def test_gleicher_seed_gleiches_ergebnis_anderer_seed_anderes_bei_poisson():
    a1, w1 = A.lauf("Poisson", 0.8, 2, 2, 1, 14000, n=500)
    a2, w2 = A.lauf("Poisson", 0.8, 2, 2, 1, 14000, n=500)
    a3, w3 = A.lauf("Poisson", 0.8, 2, 2, 1, 14001, n=500)
    assert np.array_equal(w1, w2) and np.array_equal(a1, a2)
    assert not np.array_equal(w1, w3)


def test_reihenfolge_unabhaengiger_laeufe_egal():
    vor = E.messung("Pulk-Fahrplan", 0.8, 2, 2, 8, SEEDS, n=800, warm=50)
    rueck = E.messung("Pulk-Fahrplan", 0.8, 2, 2, 8, SEEDS[::-1], n=800, warm=50)
    assert vor["mittel"] == pytest.approx(rueck["mittel"], rel=1e-12)


@pytest.mark.parametrize("quelle,m", [("Poisson", 1), ("Einzelfahrplan", 1), ("Pulk-Fahrplan", 4), ("Pulk-Fahrplan", 12)])
@pytest.mark.parametrize("c,k", [(1, 1), (2, 2), (4, 16)])
def test_wartezeit_waechst_mit_der_last_je_lauf(quelle, m, c, k):
    """Bei gleichem Seed sind Bedienzeiten gleich und alle Ankunftszeiten mit höherer Last früher (Zeiten durch λ geteilt): jede Wartezeit wächst (Kiefer-Wolfowitz-Rekursion ist monoton in den Ankunftszeiten)."""
    ws = [A.lauf(quelle, rho, c, k, m, 14003, n=600)[1] for rho in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95)]
    for kleiner, groesser in zip(ws, ws[1:]):
        assert np.all(groesser >= kleiner - 1e-12)


def test_skalierung_zeiten_mal_faktor_wartezeiten_mal_faktor():
    a = S.ankuenfte("Pulk-Fahrplan", 1.6, 400, 4, 4)
    s = S.bedienzeiten(400, 2, 4)
    for f in (0.5, 4.0):  # Potenzen von 2: exakte Skalierung in Gleitkommazahlen
        assert np.array_equal(A.knoten(a * f, s * f, 2), A.knoten(a, s, 2) * f)


@pytest.mark.parametrize("rho", [0.5, 0.8, 0.9])
@pytest.mark.parametrize("c,k", [(1, 2), (2, 2), (4, 1)])
def test_einzelfahrplan_wartet_im_mittel_weniger_als_poisson(rho, c, k):
    """Voraussetzung: gleiche Rate, gleiche Bedienzeiten je Seed, Mittel über 12 Seeds (D/G/c gegen M/G/c)."""
    ein = E.messung("Einzelfahrplan", rho, c, k, 1, SEEDS, n=3000, warm=150)["mittel"]
    po = E.messung("Poisson", rho, c, k, 1, SEEDS, n=3000, warm=150)["mittel"]
    assert ein < po


@pytest.mark.parametrize("rho", [0.5, 0.8, 0.9])
def test_pulk_wartezeit_waechst_im_mittel_mit_der_pulkgroesse(rho):
    w = [E.messung("Pulk-Fahrplan", rho, 2, 2, m, SEEDS, n=3000, warm=150)["mittel"] for m in C.M_GRID]
    assert all(b > a for a, b in zip(w, w[1:]))


def test_kritische_pulkgroesse_waechst_mit_der_last_auf_dem_grobraster():
    m_st = [E.kurve(rho, 2, 2, tuple(range(14000, 14020)))["m_stern"] for rho in (0.5, 0.8, 0.9)]
    werte = [99 if m is None else m for m in m_st]
    assert werte == sorted(werte) and werte[0] < werte[-1]


def test_zweig_jede_quelle_weicht_von_den_anderen_ab():
    v = E.vergleich(E.Settings(0.8, 2, 2, 8, 14000), (14000,))
    mittel = [v[q]["mittel"] for q in C.QUELLEN]
    assert len(set(mittel)) == 3


def test_pulk_mit_m_gleich_1_ist_der_einzelfahrplan_und_nicht_poisson():
    a = S.ankuenfte("Pulk-Fahrplan", 1.6, 100, 0, 1)
    assert np.array_equal(a, S.ankuenfte("Einzelfahrplan", 1.6, 100, 0))
    assert not np.array_equal(a, S.ankuenfte("Poisson", 1.6, 100, 0))
