"""Szene der Draufsicht (`qak_szene.py`): Format, Determinismus, ein kurzer Lauf liefert dieselbe Szene wie ein langer, die Zähler der Szene stimmen mit den Zählern des Laufs
überein (unabhängig am Rohprotokoll gezählt, mit denselben Rundungen), und die Szene benutzt nur Rechenarten, die auf jeder Plattform dasselbe liefern."""

import ast
import json
from pathlib import Path

import numpy as np
import pytest

import qak_algorithm as A
import qak_constants as C
import qak_scenario as S
import qak_szene as Z

ROOT = Path(__file__).resolve().parent.parent
QUELLEN = list(C.QUELLEN)
FAELLE = [
    dict(rho=0.8, c=2, k=2, m=8, seed=14000),
    dict(rho=0.5, c=1, k=1, m=4, seed=14001),
    dict(rho=0.95, c=4, k=16, m=16, seed=14002),
    dict(rho=0.9, c=3, k=4, m=1, seed=14003),
]


def _lauf(rho, c, k, m, seed, quelle, n):
    m_ein = 1 if quelle == "Einzelfahrplan" else m
    a = S.ankuenfte(quelle, rho * c, n, seed, m_ein)
    sv = S.bedienzeiten(n, k, seed)
    return a, A.knoten(a, sv, c), sv


def _zaehle_roh(rho, c, k, m, seed, quelle, dauer=Z.SZENE_DAUER, n=3000):
    """Unabhängige Zählung: nur numpy-Felder und `tick`, nichts aus der Szene."""
    a, w, sv = _lauf(rho, c, k, m, seed, quelle, n)
    von = Z.von_tick(rho, c)
    bis = von + dauer
    an = np.array([Z.tick(x) for x in a])
    st = np.array([Z.tick(x) for x in a + w])
    en = np.array([Z.tick(x) for x in a + w + sv])
    z = {
        "angekommen": int(((an >= von) & (an < bis)).sum()),
        "gestartet": int(((st >= von) & (st < bis)).sum()),
        "abgefertigt": int(((en >= von) & (en < bis)).sum()),
        "warte_ticks": int((st - an)[(st >= von) & (st < bis)].sum()),
    }
    verlauf_s = [int(((an <= t) & (st > t)).sum()) for t in range(von - 1, bis)]
    verlauf_b = [int(((st <= t) & (en > t)).sum()) for t in range(von - 1, bis)]
    return z, verlauf_s, verlauf_b


@pytest.mark.parametrize("quelle", QUELLEN)
@pytest.mark.parametrize("kw", FAELLE, ids=[str(f["seed"]) for f in FAELLE])
def test_zaehler_der_szene_gleich_den_zaehlern_des_laufs(kw, quelle):
    sz = Z.szene_live(quelle=quelle, **kw)
    z, vs, vb = _zaehle_roh(quelle=quelle, **kw)
    assert {k: sz["summe"][k] for k in z} == z
    assert sz["schlange"] == vs and sz["belegt"] == vb
    assert sz["summe"]["schlange_max"] == max(vs[1:])
    assert sz["ende"] == {"schlange": vs[-1], "belegt": vb[-1]}
    # Ende der Zeitleiste: Zähler am Ende = Zähler aus den Fahrzeugen
    assert sz["summe"]["angekommen"] == sum(1 for f in sz["fahrzeuge"] if f["an"] >= sz["von"])
    assert max(vb) <= kw["c"] and min(vs) >= 0


def test_rundung_und_ausschnitt_der_draufsicht():
    """README „Draufsicht“: Die Rundung auf Ticks ändert die mittlere Wartezeit des Ausschnitts um höchstens 0,013 (40 Seeds, drei Quellen, Voreinstellungen); der Abstand zur Tabelle
    kommt aus dem kurzen Fenster: Beim Standard-Seed zeigt der Ausschnitt Poisson 1,64 und den Pulk 1,48 (die Tabelle: 1,34 und 1,61)."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    von = Z.von_tick(0.8, 2)
    bis = von + Z.SZENE_DAUER
    groesster = 0.0
    for seed in C.MESS_SEEDS:
        for quelle in QUELLEN:
            a, w, _ = _lauf(0.8, 2, 2, 8, seed, quelle, 3000)
            st = np.array([Z.tick(x) for x in a + w])
            an = np.array([Z.tick(x) for x in a])
            maske = (st >= von) & (st < bis)
            groesster = max(groesster, abs(float((st - an)[maske].mean()) / Z.TICKS_JE_ZEIT - float(w[maske].mean())))
    assert groesster <= 0.013 + 1e-3 and groesster > 0
    mittel = {}
    for quelle in ("Poisson", "Pulk-Fahrplan"):
        s = Z.szene_live(0.8, 2, 2, 8, 14000, quelle)["summe"]
        mittel[quelle] = s["warte_ticks"] / s["gestartet"] / Z.TICKS_JE_ZEIT
    assert f"{mittel['Poisson']:.2f}" == "1.64" and f"{mittel['Pulk-Fahrplan']:.2f}" == "1.48" and mittel["Poisson"] > mittel["Pulk-Fahrplan"]
    assert "für Poisson 1,64 und für den Pulk-Fahrplan 1,48" in readme and "höchstens 0,013" in readme


@pytest.mark.parametrize("quelle", QUELLEN)
def test_kurzer_lauf_liefert_dieselbe_szene_wie_ein_langer(quelle):
    kw = dict(rho=0.8, c=2, k=2, m=8, seed=14000)
    kurz = Z.szene_live(quelle=quelle, **kw)                      # rechnet nur so weit wie nötig
    lang = Z.szene_live(quelle=quelle, n=6000, **kw)              # voller Lauf der Messung
    sehr_lang = Z.szene_live(quelle=quelle, n=20000, **kw)
    assert Z.szene_text(kurz) == Z.szene_text(lang) == Z.szene_text(sehr_lang)
    assert Z.szene_hash(kurz) == Z.szene_hash(lang)


def test_deterministisch_und_vom_seed_abhaengig():
    a1 = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    a2 = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    b = Z.szene_live(0.8, 2, 2, 8, 14001, "Poisson")
    assert Z.szene_text(a1) == Z.szene_text(a2) and Z.szene_hash(a1) == Z.szene_hash(a2)
    assert Z.szene_hash(a1) != Z.szene_hash(b)
    assert json.loads(Z.szene_text(a1)) == a1                      # reine JSON-Typen, verlustfrei


def test_format_und_felder():
    sz = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    assert set(sz) == {"format", "kopf", "von", "bis", "fahrzeuge", "schlange", "belegt", "summe", "ende"}
    assert sz["format"] == Z.FORMAT == 1
    assert sz["bis"] - sz["von"] == Z.SZENE_DAUER == 300 and sz["von"] == Z.von_tick(0.8, 2)
    assert len(sz["schlange"]) == len(sz["belegt"]) == Z.SZENE_DAUER + 1
    assert sz["kopf"]["c"] == 2 and sz["kopf"]["ticks_je_zeit"] == Z.TICKS_JE_ZEIT == 10
    assert sz["kopf"]["quelle"] == "Pulk-Fahrplan" and sz["kopf"]["m"] == 8 and sz["kopf"]["seed"] == 14000
    nummern = [f["nr"] for f in sz["fahrzeuge"]]
    assert nummern == sorted(nummern) and len(set(nummern)) == len(nummern)
    for f in sz["fahrzeuge"]:
        assert set(f) == {"nr", "an", "st", "en", "bed"}
        assert f["an"] < sz["bis"]
        assert all(isinstance(f[k], int) for k in ("nr", "an"))
        if f["st"] is None:
            assert f["en"] is None and f["bed"] is None
        else:
            assert f["an"] <= f["st"] < sz["bis"] and f["st"] <= (f["en"] if f["en"] is not None else sz["bis"]) and 0 <= f["bed"] < 2
        if f["en"] is not None:
            assert f["en"] >= sz["von"]                              # sonst stünde das Fahrzeug nicht in der Szene
    assert Z.szene_live(0.8, 2, 2, 8, 14000, "Poisson")["kopf"]["m"] is None
    assert Z.szene_live(0.8, 2, 2, 8, 14000, "Einzelfahrplan")["kopf"]["m"] == 1


def test_pulk_kommt_im_selben_tick_an_und_staut_sich_sichtbar():
    sz = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    je_tick = {}
    for f in sz["fahrzeuge"]:
        je_tick.setdefault(f["an"], []).append(f["nr"])
    gross = [t for t, v in je_tick.items() if len(v) == 8 and sz["von"] <= t < sz["bis"]]
    assert gross, "kein voller Pulk im Ausschnitt"
    t = gross[0]
    assert sz["schlange"][t - (sz["von"] - 1)] >= 8 - sz["kopf"]["c"]      # höchstens c Fahrzeuge des Pulks können sofort starten
    assert sz["summe"]["schlange_max"] >= 6


def test_bediener_nie_doppelt_belegt():
    for quelle in QUELLEN:
        sz = Z.szene_live(0.95, 3, 1, 12, 14004, quelle)
        je_bed = {}
        for f in sz["fahrzeuge"]:
            if f["st"] is not None:
                je_bed.setdefault(f["bed"], []).append((f["st"], f["en"] if f["en"] is not None else 10 ** 9))
        for liste in je_bed.values():
            liste.sort()
            for (s1, e1), (s2, e2) in zip(liste, liste[1:]):
                assert e1 <= s2, (quelle, e1, s2)


def test_widerspruechliches_protokoll_wird_abgelehnt():
    """Drei Fahrzeuge zugleich in Bedienung bei c = 2 geht nicht; die Szene wirft statt etwas Falsches zu zeigen."""
    a = np.array([1.0, 1.0, 1.0])
    w = np.array([0.0, 0.0, 0.0])
    s = np.array([2.0, 2.0, 2.0])
    with pytest.raises(ValueError):
        Z.szene(2, a, w, s, von=5, dauer=50)
    ok = Z.szene(3, a, w, s, von=5, dauer=50)
    assert ok["belegt"][10 - 4] == 3 and ok["summe"]["abgefertigt"] == 3          # Tick 10: alle drei in Bedienung


def test_handbeispiel_ein_bediener():
    """c = 1, Ankünfte 1,0 / 1,0 / 2,0 mit Bedienzeit je 1,0: Starts 1,0 / 2,0 / 3,0, Enden 2,0 / 3,0 / 4,0; Wartezeiten 0 / 1 / 1."""
    a = np.array([1.0, 1.0, 2.0])
    s = np.array([1.0, 1.0, 1.0])
    w = A.knoten(a, s, 1)
    assert w.tolist() == [0.0, 1.0, 1.0]
    sz = Z.szene(1, a, w, s, von=0, dauer=60)
    assert [(f["an"], f["st"], f["en"], f["bed"]) for f in sz["fahrzeuge"]] == [(10, 10, 20, 0), (10, 20, 30, 0), (20, 30, 40, 0)]
    assert sz["summe"] == {"angekommen": 3, "gestartet": 3, "abgefertigt": 3, "warte_ticks": 20, "schlange_max": 1}
    assert sz["schlange"][10 + 1] == 1 and sz["schlange"][9 + 1] == 0 and sz["schlange"][20 + 1] == 1 and sz["schlange"][30 + 1] == 0
    assert sz["belegt"][9 + 1] == 0 and sz["belegt"][10 + 1] == 1 and sz["belegt"][39 + 1] == 1 and sz["belegt"][40 + 1] == 0


def test_fahrzeuge_vor_dem_ausschnitt_zaehlen_nicht_mit_aber_laufende_schon():
    a = np.array([1.0, 1.5, 6.0])
    s = np.array([1.0, 6.0, 1.0])
    w = A.knoten(a, s, 1)
    sz = Z.szene(1, a, w, s, von=40, dauer=100)
    nummern = [f["nr"] for f in sz["fahrzeuge"]]
    assert 0 not in nummern                                                   # Fahrzeug 0 war schon vor dem Ausschnitt fertig (Tick 20)
    assert nummern == [1, 2]
    assert sz["summe"]["angekommen"] == 1 and sz["summe"]["gestartet"] == 1 and sz["summe"]["abgefertigt"] == 2
    assert sz["belegt"][0] == 1                                               # Fahrzeug 1 ist zu Beginn in Bedienung


def test_kantenfaelle_ohne_ankunft_und_nur_ein_fahrzeug():
    leer = Z.szene(2, np.array([]), np.array([]), np.array([]), von=0, dauer=20)
    assert leer["fahrzeuge"] == [] and leer["summe"] == {"angekommen": 0, "gestartet": 0, "abgefertigt": 0, "warte_ticks": 0, "schlange_max": 0}
    assert leer["schlange"] == [0] * 21 and leer["belegt"] == [0] * 21
    eins = Z.szene(1, np.array([0.5]), np.array([0.0]), np.array([0.0]), von=0, dauer=20)      # Bedienzeit 0: Start und Ende im selben Tick
    f = eins["fahrzeuge"][0]
    assert f["an"] == f["st"] == f["en"] == 5 and eins["belegt"] == [0] * 21 and eins["schlange"] == [0] * 21
    a, s = np.array([0.5, 0.6]), np.array([100.0, 1.0])
    lang = Z.szene(1, a, A.knoten(a, s, 1), s, von=0, dauer=20)                                  # nie abgefertigt im Ausschnitt
    assert lang["fahrzeuge"][0]["en"] is None and lang["summe"]["abgefertigt"] == 0 and lang["ende"]["belegt"] == 1 and lang["ende"]["schlange"] == 1


def test_tick_rundet_halbes_nach_oben_und_ist_monoton():
    assert Z.tick(0.0) == 0 and Z.tick(0.04) == 0 and Z.tick(0.05) == 1 and Z.tick(0.149) == 1 and Z.tick(2.5) == 25 and Z.tick(1e-9) == 0
    xs = np.sort(np.random.default_rng(1).uniform(0, 100, 500))
    t = [Z.tick(x) for x in xs]
    assert t == sorted(t)


def test_gleiche_quelle_gleiche_bedienzeiten_im_ausschnitt():
    """Die Fahrzeuge einer Quelle bekommen die Bedienzeiten des Laufs; ein Fahrzeug mit Nummer n hat in allen Quellen dieselbe Bedienzeit (gemeinsame Zufallszahlen)."""
    p = Z.szene_live(0.8, 2, 2, 8, 14000, "Poisson")
    q = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    sv = S.bedienzeiten(1000, 2, 14000)
    for sz, quelle in ((p, "Poisson"), (q, "Pulk-Fahrplan")):
        a = S.ankuenfte(quelle, 1.6, 1000, 14000, 8)
        w = A.knoten(a, sv, 2)
        for f in sz["fahrzeuge"][:30]:
            assert f["an"] == Z.tick(a[f["nr"]])
            assert f["st"] == Z.tick(a[f["nr"]] + w[f["nr"]]) or f["st"] is None


def test_szene_benutzt_nur_ganzzahl_und_rundungsrechnung():
    """Kein `**`, kein pow, exp, log, sqrt, sin, cos in qak_szene.py; einzige Funktion aus `math` ist floor (dieselbe Szene auf jeder Plattform)."""
    baum = ast.parse((ROOT / "qak_szene.py").read_text(encoding="utf-8"))
    for knoten in ast.walk(baum):
        assert not (isinstance(knoten, ast.BinOp) and isinstance(knoten.op, ast.Pow))
        if isinstance(knoten, ast.Call):
            f = knoten.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            assert name not in {"pow", "exp", "log", "log2", "log10", "sqrt", "sin", "cos", "tan", "random"}, name
        if isinstance(knoten, ast.Attribute) and isinstance(knoten.value, ast.Name) and knoten.value.id == "math":
            assert knoten.attr == "floor", knoten.attr
        if isinstance(knoten, ast.Constant) and isinstance(knoten.value, float):
            assert knoten.value == 0.5                                       # nur das Aufrunden in `tick`


def test_kern_bleibt_unveraendert_die_szene_liest_nur():
    """Die Szene importiert den Kern nur zum Lesen: kein Modul des Kerns importiert die Szene."""
    for name in ("qak_algorithm.py", "qak_scenario.py", "qak_evaluation.py", "qak_theorie.py", "qak_zufall.py"):
        assert "qak_szene" not in (ROOT / name).read_text(encoding="utf-8"), name


def test_referenzszene_hat_festen_hash():
    sz = Z.szene_live(0.8, 2, 2, 8, 14000, "Pulk-Fahrplan")
    assert Z.szene_hash(sz) == HASH_STANDARD


HASH_STANDARD = "e7e295c4f492672b38cfd0ebcca7bedec4000a609b13ef94b7865ea91bb7c6cb"
