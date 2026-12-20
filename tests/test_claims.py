"""Jede Zahl der README wird hier nachgerechnet (DEMO-PLAYBOOK §4, §11a): mit dem Kern, nicht aus der Tabelle gelesen.

Die Messreihe (40 Seeds 14000 bis 14039) wird einmal neu gerechnet (rund 30 s); die Tabelle `qak_tabelle.json` und die README müssen damit übereinstimmen.
Gleitkomma-Rundung: Vergleich mit relativer Toleranz 1e-9 (Summen können plattformabhängig in der letzten Stelle abweichen)."""

import re
from pathlib import Path

import numpy as np
import pytest

import qak_algorithm as A
import qak_constants as C
import qak_evaluation as E
import qak_precomputed as PRE
import qak_scenario as S
import qak_theorie as T

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SEEDS = C.MESS_SEEDS


def komma(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


@pytest.fixture(scope="module")
def haupt():
    return {rho: E.kurve(rho, 2, 2, SEEDS) for rho in C.RHO_TABELLE}


def zelle(kv, m):
    return next(z for z in kv["zeilen"] if z["m"] == m)


def test_messaufbau_steht_wie_in_der_readme():
    assert len(SEEDS) == 40 and SEEDS[0] == 14000 and SEEDS[-1] == 14039
    assert C.N_ANK == 6000 and C.WARM == 300 and C.M_GRID == (1, 2, 3, 4, 5, 6, 8, 10, 12, 16) and C.Z_SCHWELLE == 2.0 and C.LIVE_SEEDS == 5
    assert "14000 bis 14039" in README and "6000 Ankünfte" in README and "Ankünfte 301 bis 6000" in README


def test_haupttabelle_stimmt_mit_neuberechnung_und_readme(haupt):
    tab = PRE.tabelle()
    zeilen = {l.split("|")[1].strip(): [c.strip() for c in l.split("|")[2:-1]] for l in README.splitlines() if re.match(r"\| 0,[5-9] \|", l)}
    assert set(zeilen) == {komma(r, 1) for r in C.RHO_TABELLE}
    for h in tab["haupt"]:
        kv = haupt[h["rho"]]
        assert kv["poisson"]["mittel"] == pytest.approx(h["poisson"]["mittel"], rel=1e-9)
        assert kv["m_stern"] == h["m_stern"]
        for z in kv["zeilen"]:
            assert z["mittel"] == pytest.approx(next(y for y in h["zeilen"] if y["m"] == z["m"])["mittel"], rel=1e-9)
        erwartet = [komma(kv["poisson"]["mittel"]), komma(zelle(kv, 1)["mittel"]), komma(zelle(kv, 4)["mittel"]), komma(zelle(kv, 8)["mittel"]), komma(zelle(kv, 16)["mittel"]), str(kv["m_stern"])]
        assert zeilen[komma(h["rho"], 1)] == erwartet, h["rho"]


def test_standardfehler_der_tabelle(haupt):
    po9 = haupt[0.9]["poisson"]["se"]
    assert round(po9, 2) == 0.08
    andere = [z["se"] for kv in haupt.values() for z in kv["zeilen"] if z["m"] in (1, 4, 8, 16)] + [kv["poisson"]["se"] for r, kv in haupt.items() if r != 0.9]
    assert max(andere) <= 0.03 + 0.005 and max(andere) > 0.0
    assert "höchstens 0,08 (Poisson bei ρ = 0,9), sonst höchstens 0,03" in README


def test_h1a_bis_h1f(haupt):
    po = {r: kv["poisson"] for r, kv in haupt.items()}
    assert all(zelle(haupt[r], 1)["mittel"] < 0.5 * po[r]["mittel"] for r in (0.6, 0.8, 0.9))                       # H1a
    assert E.schlechter(zelle(haupt[0.6], 8), po[0.6]) and E.schlechter(zelle(haupt[0.8], 8), po[0.8])               # H1b
    assert E.schlechter(po[0.9], zelle(haupt[0.9], 8))
    assert [haupt[r]["m_stern"] for r in C.RHO_TABELLE] == [4, 4, 5, 8, 16]                                          # H1c, H1d, H1e
    for kv in haupt.values():                                                                                        # H1f
        for a, b in zip(kv["zeilen"], kv["zeilen"][1:]):
            assert not E.schlechter({"mittel": a["mittel"], "se": a["se"]}, {"mittel": b["mittel"], "se": b["se"]})
    assert "0,31 gegen 1,34 bei ρ = 0,8" in README and "(2,16 gegen 3,09)" in README
    assert komma(zelle(haupt[0.8], 1)["mittel"]) == "0,31" and komma(po[0.8]["mittel"]) == "1,34"
    assert komma(zelle(haupt[0.9], 8)["mittel"]) == "2,16" and komma(po[0.9]["mittel"]) == "3,09"
    assert "4, 4, 5, 8, 16 bei ρ = 0,5 / 0,6 / 0,7 / 0,8 / 0,9" in README


def test_streuung_und_bedienerzahl(haupt):
    k_st = [E.kurve(0.8, 2, k, SEEDS)["m_stern"] if k != 2 else haupt[0.8]["m_stern"] for k in C.K_CHOICES]
    c_st = [E.kurve(0.8, c, 2, SEEDS)["m_stern"] if c != 2 else haupt[0.8]["m_stern"] for c in (1, 2, 4)]
    assert k_st == [10, 8, 8, 8] and all(b <= a for a, b in zip(k_st, k_st[1:]))
    assert c_st == [8, 8, 10] and all(b >= a for a, b in zip(c_st, c_st[1:]))
    tab = PRE.tabelle()
    assert [r["m_stern"] for r in tab["k_reihe"]] == k_st and [r["m_stern"] for r in tab["c_reihe"]] == c_st
    assert "m\\* = 10, 8, 8, 8 bei Erlang-k-Bedienung mit k = 1, 2, 4, 16" in README and "m\\* = 8, 8, 10 bei c = 1, 2, 4" in README
    # Die Werte hängen an knappen Gleichständen (README): k = 1 und c = 4 liegen mit dem Pulk von 8 knapp unter der 2-Standardfehler-Schwelle.
    for reihe, schluessel, wert in ((tab["k_reihe"], "k", 1), (tab["c_reihe"], "c", 4)):
        r = next(x for x in reihe if x[schluessel] == wert)
        pulk8 = next(z for z in r["zeilen"] if z["m"] == 8)
        diff = pulk8["mittel"] - r["poisson"]["mittel"]
        schwelle = C.Z_SCHWELLE * float(np.hypot(pulk8["se"], r["poisson"]["se"]))
        assert 0 < diff < schwelle and r["m_stern"] == 10
    r1 = next(x for x in tab["k_reihe"] if x["k"] == 1)
    z8 = next(z for z in r1["zeilen"] if z["m"] == 8)
    assert (komma(z8["mittel"]), komma(r1["poisson"]["mittel"])) == ("1,87", "1,80") and "1,87 gegen 1,80 (Differenz 0,07" in README
    r4 = next(x for x in tab["c_reihe"] if x["c"] == 4)
    z8 = next(z for z in r4["zeilen"] if z["m"] == 8)
    assert (komma(z8["mittel"]), komma(r4["poisson"]["mittel"])) == ("0,58", "0,57") and "0,58 gegen 0,57" in README


def test_allen_cunneen_abstaende(haupt):
    ab = {}
    for rho in (0.6, 0.8, 0.9):
        for q, m in (("Poisson", 1), ("Einzelfahrplan", 1), ("Pulk-Fahrplan", 8)):
            meas = haupt[rho]["poisson"] if q == "Poisson" else zelle(haupt[rho], m)
            ab[(rho, q)] = E.abstand_prozent(T.allen_cunneen(rho, 2, 2, T.ca2(q, m)), meas["mittel"])
    for q, text in (("Poisson", "−3,5 / −0,6 / +3,5 %"), ("Einzelfahrplan", "+159,0 / +41,5 / +17,4 %"), ("Pulk-Fahrplan", "+48,9 / +315,3 / +640,5 %")):
        zahlen = " / ".join(f"{ab[(r, q)]:+.1f}".replace(".", ",").replace("-", "−") for r in (0.6, 0.8, 0.9)) + " %"
        assert zahlen == text, q
        assert text in README
    assert all(abs(ab[(r, "Poisson")]) <= 5 for r in (0.6, 0.8, 0.9))                                               # H-AC1
    assert not all(ab[(r, "Einzelfahrplan")] > 25 for r in (0.6, 0.8, 0.9)) and ab[(0.9, "Einzelfahrplan")] < 25    # H-AC2 widerlegt
    assert all(ab[(r, "Pulk-Fahrplan")] > 0 for r in (0.6, 0.8, 0.9)) and ab[(0.8, "Pulk-Fahrplan")] > 100 and ab[(0.9, "Pulk-Fahrplan")] > 100  # H-AC3
    assert all(ab[(r, q)] > 0 for r in (0.6, 0.8, 0.9) for q in ("Einzelfahrplan", "Pulk-Fahrplan"))               # „überschätzt beide Fahrpläne bei allen drei Lasten“
    assert "bei ρ = 0,9 sind es 17,4 %" in README and "Betrag höchstens 5 %" in README


def test_gegenproben_des_kerns():
    ergebnisse = []
    faelle = [("M/M/1", 1, 1, r) for r in (0.6, 0.8)] + [("M/M/2", 2, 1, r) for r in (0.6, 0.8)] + [(f"M/E{k}/1", 1, k, r) for k in (2, 4, 16) for r in (0.6, 0.8)]
    for name, c, k, rho in faelle:
        w = [A.knoten(S.ankuenfte("Poisson", rho * c, 20000, s), S.bedienzeiten(20000, k, s), c)[C.WARM:].mean() for s in SEEDS]
        mw, se = E.mittel_se(w)
        ergebnisse.append(abs(mw - T.exakt_poisson(rho, c, k)) / se)
    for rho in (0.5, 0.8):
        w = [A.knoten(S.ankuenfte("Poisson", rho, 20000, s), np.ones(20000), 1)[C.WARM:].mean() for s in SEEDS]
        mw, se = E.mittel_se(w)
        ergebnisse.append(abs(mw - T.md1_wq(rho)) / se)
    assert len(ergebnisse) == 12 and max(ergebnisse) <= 3.0
    assert round(max(ergebnisse), 1) == 1.9
    assert "12 Proben" in README and "der größte Abstand ist 1,9" in README
    tab = PRE.tabelle()
    assert len(tab["orakel"]) == 12 and max(o["abstand_se"] for o in tab["orakel"]) <= 3.0


def test_urteile():
    tab = PRE.tabelle()
    u = {x["name"]: x["bestaetigt"] for x in tab["urteile"]}
    assert len(u) == 12 and sum(u.values()) == 11 and [n for n, b in u.items() if not b] == ["H-AC2"]
    assert "11 von 12 bestätigt" in README and "H-AC2" in README


def test_live_lauf_beim_standard_seed_ist_die_aus_den_ersten_fuenf_der_40():
    live = E.messung("Poisson", 0.8, 2, 2, 1, E.seeds_von(14000))
    ersten_fuenf = E.messung("Poisson", 0.8, 2, 2, 1, SEEDS[:5])
    assert live == ersten_fuenf


def test_zahl_der_ankuenfte_je_quelle_ist_gleich_und_rate_gleich():
    for q, m in (("Poisson", 1), ("Einzelfahrplan", 1), ("Pulk-Fahrplan", 8)):
        a, w = A.lauf(q, 0.8, 2, 2, m, 14000)
        assert len(a) == len(w) == C.N_ANK
