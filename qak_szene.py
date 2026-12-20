"""Szene der Draufsicht: bildet das Protokoll eines Laufs (Ankunft, Start, Ende je Fahrzeug) als JSON-Struktur ab, die `qak_draufsicht.html` abspielt.

Die Szene rechnet nichts Neues. Sie liest nur die Zeitstempel des Laufs (Ankunft a, Wartezeit w, Bedienzeit s) und rundet sie auf Ticks zu je einer Zehntel Bedienzeit
(`tick = floor(10 t + 0.5)`; nur Multiplikation, Addition und Abrunden, kein pow, exp oder log, daher bei gleichen Läufen praktisch auf jeder Plattform dieselbe Szene; die Zeitstempel des Kerns kommen aus Gleitkommarechnung, deren letzte Stelle abweichen kann). Daraus leitet sie ab, was sich folgern
lässt: den Bediener, an dem ein Fahrzeug bedient wird (der niedrigste freie, aus Start und Ende), die Länge der Schlange und die Zahl belegter Bediener am Ende jedes Ticks.
Der Kern (`qak_algorithm.py`, `qak_scenario.py`) bleibt unverändert.

Der Ausschnitt ist [von, bis) in Ticks mit bis = von + dauer; gezeigt werden die Stände am Ende der Ticks von − 1 (Anfangsstand, alle Zähler 0) bis bis − 1. Ereignisse ab `bis`
stehen nicht in der Szene (None), damit sie nicht von der Länge des Laufs abhängt: eine Szene aus einem kurzen Lauf ist dieselbe wie die aus dem langen Lauf. Das Format steht in
ANIMATION.md. Modellannahmen, keine Branchendaten."""

import hashlib
import json
import math
from pathlib import Path

import qak_algorithm as A
import qak_constants as C
import qak_scenario as S

VORLAGE = Path(__file__).resolve().parent / "qak_draufsicht.html"
FORMAT = 1
TICKS_JE_ZEIT = 10           # Ticks je Bedienzeit
SZENE_DAUER = 300            # Ticks des Ausschnitts der App (30 Bedienzeiten, wie ZEITFENSTER)
UNENDLICH = 1000000000       # Tick "nie" für die Zuordnung der Bediener


def tick(t: float) -> int:
    """Tick einer Zeit in Bedienzeiten: auf Zehntel gerundet (Halbes nach oben)."""
    return int(math.floor(t * TICKS_JE_ZEIT + 0.5))


def _bis(x: int, bis: int):
    return x if x < bis else None


def szene(c: int, a, w, s, von: int, dauer: int, kopf: dict | None = None) -> dict:
    """Szene für den Ausschnitt [von, von + dauer) aus den Feldern eines Laufs: Ankunftszeiten `a` (aufsteigend), Wartezeiten `w`, Bedienzeiten `s` (alle in Bedienzeiten).
    Die Felder dürfen länger sein als der Ausschnitt. Wirft ValueError, wenn das Protokoll sich widerspricht (mehr als c Fahrzeuge zugleich in Bedienung)."""
    bis = von + dauer
    fahrzeuge = []
    for nr in range(len(a)):
        an = tick(float(a[nr]))
        if an >= bis:
            break
        st = tick(float(a[nr]) + float(w[nr]))
        en = tick(float(a[nr]) + float(w[nr]) + float(s[nr]))
        st_, en_ = _bis(st, bis), _bis(en, bis)
        if en_ is not None and en_ < von:
            continue                      # schon vor dem Ausschnitt abgefertigt
        fahrzeuge.append({"nr": nr, "an": an, "st": st_, "en": en_, "bed": None})
    # Bediener: je Fahrzeug in der Reihenfolge von (Start, Nummer) der niedrigste Bediener, der zum Start frei ist
    belegt_bis = [-UNENDLICH] * c            # Endtick der laufenden Bedienung je Bediener (UNENDLICH: belegt über den Ausschnitt hinaus)
    for f in sorted((f for f in fahrzeuge if f["st"] is not None), key=lambda f: (f["st"], f["nr"])):
        for j in range(c):
            if belegt_bis[j] <= f["st"]:
                f["bed"] = j
                belegt_bis[j] = f["en"] if f["en"] is not None else UNENDLICH
                break
        else:
            raise ValueError("mehr als %d Fahrzeuge zugleich in Bedienung bei Tick %d" % (c, f["st"]))
    lang = dauer + 1
    schlange, belegt = [], []
    for j in range(lang):
        t = von - 1 + j
        schlange.append(sum(1 for f in fahrzeuge if f["an"] <= t and (f["st"] is None or f["st"] > t)))
        belegt.append(sum(1 for f in fahrzeuge if f["st"] is not None and f["st"] <= t and (f["en"] is None or f["en"] > t)))
    gestartet = [f for f in fahrzeuge if f["st"] is not None and f["st"] >= von]
    summe = {"angekommen": sum(1 for f in fahrzeuge if f["an"] >= von), "gestartet": len(gestartet), "abgefertigt": sum(1 for f in fahrzeuge if f["en"] is not None and f["en"] >= von),
             "warte_ticks": sum(f["st"] - f["an"] for f in gestartet), "schlange_max": max(schlange[1:]) if dauer > 0 else 0}
    kopf_aus = {"c": c, "ticks_je_zeit": TICKS_JE_ZEIT}
    kopf_aus.update(kopf or {})
    return {"format": FORMAT, "kopf": kopf_aus, "von": von, "bis": bis, "fahrzeuge": fahrzeuge, "schlange": schlange, "belegt": belegt, "summe": summe,
            "ende": {"schlange": schlange[-1], "belegt": belegt[-1]}}


def von_tick(rho: float, c: int) -> int:
    """Beginn des Ausschnitts (gleich für alle Quellen): Zeit, zu der bei der mittleren Rate rho · c die Ankunft Nummer WARM fällig wäre."""
    return tick(C.WARM / (rho * c))


def szene_live(rho: float, c: int, k: int, m: int, seed: int, quelle: str, dauer: int = SZENE_DAUER, n: int | None = None) -> dict:
    """Rechnet den Lauf so weit, dass alle Ankünfte des Ausschnitts darin liegen, und baut die Szene daraus. `n` erzwingt die Zahl der Ankünfte des Laufs (nur für Tests:
    jeder ausreichend lange Lauf liefert dieselbe Szene)."""
    lam = rho * c
    von = von_tick(rho, c)
    bis = von + dauer
    m_ein = 1 if quelle == "Einzelfahrplan" else m
    anzahl = n if n is not None else 64
    while True:
        a = S.ankuenfte(quelle, lam, anzahl, seed, m_ein)
        if n is not None or tick(float(a[-1])) >= bis:
            break
        anzahl *= 2
    sv = S.bedienzeiten(anzahl, k, seed)
    w = A.knoten(a, sv, c)
    kopf = {"rho": rho, "k": k, "m": m_ein if quelle != "Poisson" else None, "seed": seed, "quelle": quelle}
    return szene(c, a, w, sv, von, dauer, kopf)


def szene_text(sz: dict) -> str:
    """Kanonische Textform der Szene (für Hash und Einbettung): Schlüssel sortiert, keine Leerzeichen."""
    return json.dumps(sz, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def szene_hash(sz: dict) -> str:
    return hashlib.sha256(szene_text(sz).encode("utf-8")).hexdigest()


def felder_quellen(gewaehlt: str) -> tuple[str, str]:
    """Die zwei Quellen nebeneinander: Poisson und die gewählte Quelle; ist Poisson gewählt, steht daneben der Pulk-Fahrplan."""
    return ("Poisson", C.QUELLEN[2] if gewaehlt == "Poisson" else gewaehlt)


def seite(felder: list, dunkel: bool = False) -> str:
    """HTML der Draufsicht. `felder`: Liste von (Titel, Szene), ein oder zwei Felder. Nur selbst erzeugte Daten übergeben. `<` steht im Datenblock als JSON-Escape,
    damit kein Text den Block beenden kann."""
    daten = {"dunkel": bool(dunkel), "felder": [{"titel": titel, "szene": sz} for titel, sz in felder]}
    text = json.dumps(daten, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")
    return VORLAGE.read_text(encoding="utf-8").replace("__DATEN__", text)
