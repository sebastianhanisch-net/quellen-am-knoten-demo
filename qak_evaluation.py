"""Kennzahlen, Verdikt-Logik und die Messreihen (Live-Lauf und Tabelle).

Mess­größen: je Lauf die mittlere Wartezeit der Ankünfte 301 bis 6000 (die ersten 300 sind das Einschwingen) und deren 90-%-Quantil
(linear interpoliert); danach Mittel und Standardfehler (Standardabweichung / Wurzel aus der Zahl der Seeds) über die Seeds."""

from dataclasses import dataclass

import numpy as np

import qak_algorithm as A
import qak_constants as C
import qak_theorie as T


@dataclass(frozen=True)
class Settings:
    rho: float = C.DEFAULT_RHO
    c: int = C.DEFAULT_C
    k: int = C.DEFAULT_K
    m: int = C.DEFAULT_M
    seed: int = C.DEFAULT_SEED
    quelle: str = C.DEFAULT_QUELLE
    minuten: int = C.DEFAULT_MIN


def mittel_se(x) -> tuple[float, float]:
    a = np.asarray(x, dtype=float)
    se = float(a.std(ddof=1) / np.sqrt(len(a))) if len(a) > 1 else 0.0
    return float(a.mean()), se


def seeds_von(start: int, anzahl: int = C.LIVE_SEEDS) -> tuple[int, ...]:
    return tuple(range(start, start + anzahl))


def messung(quelle: str, rho: float, c: int, k: int, m: int, seeds, n: int = C.N_ANK, warm: int = C.WARM) -> dict:
    """Mittel und Standardfehler der mittleren Wartezeit und des 90-%-Quantils über die Seeds."""
    mittel, p90 = [], []
    for s in seeds:
        _, w = A.lauf(quelle, rho, c, k, m, s, n)
        w = w[warm:]
        mittel.append(w.mean())
        p90.append(np.quantile(w, 0.9))
    mw, se = mittel_se(mittel)
    p, pse = mittel_se(p90)
    return {"mittel": mw, "se": se, "p90": p, "p90_se": pse, "n_seeds": len(tuple(seeds))}


def vergleich(s: Settings, seeds) -> dict:
    """Die drei Quellen bei gleicher Last: Poisson, Einzelfahrplan (m = 1), Pulk-Fahrplan (m aus den Einstellungen)."""
    return {q: messung(q, s.rho, s.c, s.k, s.m, seeds) for q in C.QUELLEN}


def kurve(rho: float, c: int, k: int, seeds, grid=C.M_GRID) -> dict:
    """Wartezeit des Pulk-Fahrplans über die Pulkgröße, dazu Poisson; m* nach der Regel „mindestens 2 Standardfehler über Poisson“."""
    po = messung("Poisson", rho, c, k, 1, seeds)
    zeilen = [{"m": m, **messung("Pulk-Fahrplan", rho, c, k, m, seeds)} for m in grid]
    return {"poisson": po, "zeilen": zeilen, "m_stern": m_stern(zeilen, po)}


def schlechter(a: dict, b: dict, z: float = C.Z_SCHWELLE) -> bool:
    """a wartet länger als b um mindestens z Standardfehler der Differenz (Wurzel aus der Summe der Quadrate beider Standardfehler)."""
    return a["mittel"] - b["mittel"] > z * float(np.hypot(a["se"], b["se"]))


def m_stern(zeilen: list[dict], poisson: dict) -> int | None:
    """Kleinste Pulkgröße der Zeilen, die länger wartet als Poisson (mindestens 2 Standardfehler); None, wenn keine."""
    for z in zeilen:
        if schlechter(z, poisson):
            return z["m"]
    return None


def abstand_prozent(formel: float, messwert: float) -> float | None:
    """(Formel - Messung) / Messung in Prozent; ohne Messwert (0) gibt es keinen relativen Abstand."""
    return None if messwert <= 0 else 100.0 * (formel - messwert) / messwert


def formel_tabelle(s: Settings, v: dict) -> list[dict]:
    """Je Quelle: Messung, Allen-Cunneen mit ca² der Quelle, Abstand; für Poisson dazu die exakte Formel (wo sie im Programm steht)."""
    zeilen = []
    for q in C.QUELLEN:
        m = 1 if q == "Einzelfahrplan" else s.m
        ac = T.allen_cunneen(s.rho, s.c, s.k, T.ca2(q, m))
        zeilen.append({"quelle": q, "m": m, "ca2": T.ca2(q, m), "messung": v[q]["mittel"], "se": v[q]["se"], "ac": ac,
                       "abstand": abstand_prozent(ac, v[q]["mittel"]),
                       "exakt": T.exakt_poisson(s.rho, s.c, s.k) if q == "Poisson" else None})
    return zeilen


def verdict_quelle(po: dict, ein: dict, pulk: dict, m: int) -> tuple[str, str]:
    """Verdikt der Kernfrage als (Art, Text); reine Funktion. po, ein, pulk: Messungen {mittel, se}. Prozent beziehen sich auf die Wartezeit von Poisson."""
    if po["mittel"] <= 0:
        return "info", "Die Zufalls-Quelle wartet praktisch gar nicht; ein Prozentvergleich ist hier nicht sinnvoll."
    p = po["mittel"]
    ein_pct = 100.0 * (p - ein["mittel"]) / p
    kopf = f"Der Einzelfahrplan wartet etwa **{abs(ein_pct):.0f} % {'weniger' if ein_pct >= 0 else 'mehr'}** als Zufall. "
    if schlechter(pulk, po):
        pct = 100.0 * (pulk["mittel"] - p) / p
        return "warning", kopf + f"Der Pulk-Fahrplan mit m = {m} wartet dagegen etwa **{pct:.0f} % mehr** als Zufall (die Prozentzahl streut bei wenigen Läufen). Deutung, keine Messung: Die Pulk-Ankünfte kosten mehr Wartezeit, als der feste Takt einspart."
    if schlechter(po, pulk):
        pct = 100.0 * (p - pulk["mittel"]) / p
        return "success", kopf + f"Auch der Pulk-Fahrplan mit m = {m} wartet etwa **{pct:.0f} % weniger** als Zufall (die Prozentzahl streut bei wenigen Läufen): Bei dieser Last schlägt in dieser Messung selbst der Pulk den Zufall."
    return "info", kopf + f"Der Pulk-Fahrplan mit m = {m} liegt von Zufall nicht um mindestens {C.Z_SCHWELLE:.0f} Standardfehler entfernt: kein sicherer Unterschied."


def verdict_kurve(m_st: int | None, m: int, rho: float) -> tuple[str, str]:
    """Verdikt des Kurven-Experiments: kritische Pulkgröße m* und die Lage der gewählten Pulkgröße."""
    if m_st is None:
        return "info", (f"Bei ρ = {_k2(rho)} wartet kein Pulk-Fahrplan der Kurve (m bis {C.M_GRID[-1]}) um mindestens {C.Z_SCHWELLE:.0f} Standardfehler länger als Zufall: "
                        "die kritische Pulkgröße liegt jenseits der Kurve.")
    lage = f"Ihr Pulk m = {m} liegt " + ("darunter" if m < m_st else "auf oder darüber")
    return "info", (f"Bei ρ = {_k2(rho)} wartet der Pulk-Fahrplan ab **m\\* = {m_st}** länger als Zufall (Gitter {', '.join(map(str, C.M_GRID))}). {lage}.")


def zeitfenster(s: Settings) -> dict:
    """Ein Lauf je Quelle (Seed der Einstellungen); je Quelle die Ankünfte und Wartezeiten im Fenster der Länge ZEITFENSTER ab der 301. Ankunft, Zeit relativ zum Fensterbeginn."""
    out = {}
    for q in C.QUELLEN:
        a, w = A.lauf(q, s.rho, s.c, s.k, s.m, s.seed)
        t0 = a[C.WARM]
        maske = (a >= t0) & (a < t0 + C.ZEITFENSTER)
        out[q] = {"t": a[maske] - t0, "w": w[maske]}
    return out


def verdict_formel(zeilen: list[dict]) -> tuple[str, str]:
    """Verdikt des Formel-Experiments: nennt den Abstand der Näherung je Quelle (Formel minus Messung, in Prozent der Messung)."""
    teile = []
    for z in zeilen:
        teile.append(f"{z['quelle']}: " + ("kein relativer Abstand (Messung 0)" if z["abstand"] is None else f"{z['abstand']:+.0f} %"))
    return "info", "Abstand der Allen-Cunneen-Näherung zur Messung: " + "; ".join(teile) + ". Für die Fahrpläne ist die Formel hier mechanisch mit ca² = 0 bzw. m − 1 angewandt; ihr Abstand ist eine Messung dieser Demo, keine Aussage über die Näherung allgemein."


def _k2(x: float) -> str:
    """Zahl mit zwei Stellen und Dezimalkomma."""
    return f"{x:.2f}".replace(".", ",")
