"""Messreihe der Demo: vorgerechnete Tabelle (`qak_tabelle.json`) und Bericht (`tools/ERGEBNIS.md`) mit den Seeds 14000 bis 14039.

Die Hypothesen stehen in `tools/HYPOTHESEN.md` und wurden vor dem ersten Lauf geschrieben. Aufruf aus dem Demo-Ordner:
    <python> tools/messreihe.py
Dauer rund zwei bis drei Minuten. Schreibt nur die beiden Dateien; die Tests (`tests/test_claims.py`) rechnen die genannten Zellen unabhängig nach."""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import qak_algorithm as A  # noqa: E402
import qak_constants as C  # noqa: E402
import qak_evaluation as E  # noqa: E402
import qak_scenario as S  # noqa: E402
import qak_theorie as T  # noqa: E402

SEEDS = C.MESS_SEEDS
K_STAND, C_STAND = C.DEFAULT_K, C.DEFAULT_C
URTEILE = []
OUT = []


def p(text=""):
    OUT.append(text)


def f(d):
    return f"{d['mittel']:.2f} ± {d['se']:.2f}"


def urteil(name, bedingung, text):
    URTEILE.append({"name": name, "bestaetigt": bool(bedingung), "text": text})


def stern(x):
    return str(x) if x is not None else "> 16"


# ---------------- Gegenproben des Kerns
def lauf_mittel(a_fn, c, n=20000):
    w = []
    for s in SEEDS:
        a, sv = a_fn(s)
        w.append(A.knoten(a, sv, c)[C.WARM:].mean())
    return E.mittel_se(w)


orakel = []
p("# Ergebnis der Messreihe (Seeds 14000 bis 14039)\n")
p("Hypothesen und Schwellen standen vorab in `tools/HYPOTHESEN.md`. Zeiten in Bedienzeiten, Mittel ± Standardfehler über 40 Seeds; "
  f"Läufe mit {C.N_ANK} Ankünften (Gegenproben: 20000), die ersten {C.WARM} werden nicht gewertet.\n")
p("## Gegenproben des Kerns\n")
p("| Probe | gemessen | exakt | Abstand in Standardfehlern |\n|---|---|---|---|")
ok_o = True
for name, c, k, rho in (("O1 M/M/1", 1, 1, 0.6), ("O1 M/M/1", 1, 1, 0.8), ("O1 M/M/2", 2, 1, 0.6), ("O1 M/M/2", 2, 1, 0.8),
                        ("O2 M/E2/1", 1, 2, 0.6), ("O2 M/E2/1", 1, 2, 0.8), ("O2 M/E4/1", 1, 4, 0.6), ("O2 M/E4/1", 1, 4, 0.8),
                        ("O2 M/E16/1", 1, 16, 0.6), ("O2 M/E16/1", 1, 16, 0.8)):
    mw, se = lauf_mittel(lambda s, c=c, k=k, rho=rho: (S.ankuenfte("Poisson", rho * c, 20000, s), S.bedienzeiten(20000, k, s)), c)
    ex = T.exakt_poisson(rho, c, k)
    ab = abs(mw - ex) / se
    ok_o &= ab <= 3
    orakel.append({"name": f"{name}, ρ = {rho}", "gemessen": mw, "se": se, "exakt": ex, "abstand_se": ab})
    p(f"| {name}, ρ = {rho} | {mw:.2f} ± {se:.2f} | {ex:.3f} | {ab:.1f} |")
for rho in (0.5, 0.8):
    mw, se = lauf_mittel(lambda s, rho=rho: (S.ankuenfte("Poisson", rho, 20000, s), np.ones(20000)), 1)
    ex = rho / (2 * (1 - rho))
    ab = abs(mw - ex) / se
    ok_o &= ab <= 3
    orakel.append({"name": f"O3 M/D/1, ρ = {rho}", "gemessen": mw, "se": se, "exakt": ex, "abstand_se": ab})
    p(f"| O3 M/D/1, ρ = {rho} | {mw:.2f} ± {se:.2f} | {ex:.3f} | {ab:.1f} |")
urteil("O1–O3", ok_o, "M/M/c (Erlang C), M/E_k/1 (Pollaczek-Chintschin) und M/D/1 innerhalb 3 Standardfehler")

# ---------------- Kurve Wartezeit gegen Pulkgröße
p("\n## Kurve Wartezeit gegen Pulkgröße (c = 2, Erlang-2-Bedienung)\n")
p("Spalte `m*` = kleinste Pulkgröße, die mindestens 2 Standardfehler über Poisson liegt.\n")
p("| ρ | Poisson | " + " | ".join(f"m = {m}" for m in C.M_GRID) + " | m* |\n|---|---|" + "---|" * len(C.M_GRID) + "---|")
haupt = []
for rho in C.RHO_TABELLE:
    kv = E.kurve(rho, C_STAND, K_STAND, SEEDS)
    haupt.append({"rho": rho, **kv})
    p(f"| {rho} | {f(kv['poisson'])} | " + " | ".join(f(z) for z in kv["zeilen"]) + f" | {stern(kv['m_stern'])} |")
H = {h["rho"]: h for h in haupt}


def zeile(rho, m):
    return next(z for z in H[rho]["zeilen"] if z["m"] == m)


urteil("H1a", all(zeile(r, 1)["mittel"] < 0.5 * H[r]["poisson"]["mittel"] for r in (0.6, 0.8, 0.9)), "Einzelfahrplan unter der Hälfte von Poisson bei ρ = 0,6, 0,8, 0,9")
urteil("H1b", E.schlechter(zeile(0.6, 8), H[0.6]["poisson"]) and E.schlechter(zeile(0.8, 8), H[0.8]["poisson"]) and E.schlechter(H[0.9]["poisson"], zeile(0.9, 8)),
       "Pulk 8: länger als Poisson bei 0,6 und 0,8, kürzer bei 0,9")
werte = [H[r]["m_stern"] if H[r]["m_stern"] else 99 for r in C.RHO_TABELLE]
urteil("H1c", all(b >= a for a, b in zip(werte, werte[1:])), "m* nicht fallend über ρ: " + ", ".join(stern(H[r]["m_stern"]) for r in C.RHO_TABELLE))
urteil("H1d", H[0.9]["m_stern"] is None or H[0.9]["m_stern"] > 8, "m* bei ρ = 0,9 größer als 8")
urteil("H1e", [H[r]["m_stern"] for r in C.RHO_TABELLE] == [4, 4, 5, 8, 16], "m* = " + ", ".join(stern(H[r]["m_stern"]) for r in C.RHO_TABELLE) + " (erwartet 4, 4, 5, 8, 16)")
mono = all(not E.schlechter({"mittel": a["mittel"], "se": a["se"]}, {"mittel": b["mittel"], "se": b["se"]}) for r in C.RHO_TABELLE
           for a, b in zip(H[r]["zeilen"], H[r]["zeilen"][1:]))
urteil("H1f", mono, "Wartezeit des Pulk-Fahrplans nicht fallend in m (jeder Schritt höchstens 2 Standardfehler unter dem Vorgänger) bei allen fünf ρ")

# ---------------- Bedienstreuung und Bedienerzahl
p("\n## Bedienstreuung und Bedienerzahl (ρ = 0,8)\n")
p("| Fall | Poisson | " + " | ".join(f"m = {m}" for m in C.M_GRID) + " | m* |\n|---|---|" + "---|" * len(C.M_GRID) + "---|")
k_reihe, c_reihe = [], []
for k in C.K_CHOICES:
    kv = H[0.8] if k == K_STAND else E.kurve(0.8, C_STAND, k, SEEDS)
    k_reihe.append({"k": k, **kv})
    p(f"| c = 2, k = {k} | {f(kv['poisson'])} | " + " | ".join(f(z) for z in kv["zeilen"]) + f" | {stern(kv['m_stern'])} |")
for c in (1, 2, 4):
    kv = H[0.8] if c == C_STAND else E.kurve(0.8, c, K_STAND, SEEDS)
    c_reihe.append({"c": c, **kv})
    p(f"| c = {c}, k = 2 | {f(kv['poisson'])} | " + " | ".join(f(z) for z in kv["zeilen"]) + f" | {stern(kv['m_stern'])} |")
mk_ = [r["m_stern"] if r["m_stern"] else 99 for r in k_reihe]
urteil("H-K", all(b <= a for a, b in zip(mk_, mk_[1:])), "m* über k = 1, 2, 4, 16 nicht wachsend: " + ", ".join(stern(r["m_stern"]) for r in k_reihe))
mc_ = [r["m_stern"] if r["m_stern"] else 99 for r in c_reihe]
urteil("H-C", all(b >= a for a, b in zip(mc_, mc_[1:])), "m* über c = 1, 2, 4 nicht fallend: " + ", ".join(stern(r["m_stern"]) for r in c_reihe))

# ---------------- Allen-Cunneen
p("\n## Allen-Cunneen als Näherung mit Abstand (c = 2, Erlang-2-Bedienung)\n")
p("Abstand = (Formel − Messung) / Messung.\n")
p("| ρ | Quelle | ca² | Messung | Allen-Cunneen | Abstand |\n|---|---|---|---|---|---|")
ac_rows = []
for rho in (0.6, 0.8, 0.9):
    for q, m in (("Poisson", 1), ("Einzelfahrplan", 1), ("Pulk-Fahrplan", 8)):
        meas = H[rho]["poisson"] if q == "Poisson" else zeile(rho, m)
        ca2 = T.ca2(q, m)
        ac = T.allen_cunneen(rho, C_STAND, K_STAND, ca2)
        ab = E.abstand_prozent(ac, meas["mittel"])
        ac_rows.append({"rho": rho, "quelle": q, "m": m, "ca2": ca2, "messung": meas["mittel"], "se": meas["se"], "ac": ac, "abstand": ab})
        p(f"| {rho} | {q}{' m = 8' if q == 'Pulk-Fahrplan' else ''} | {ca2:g} | {f(meas)} | {ac:.3f} | {ab:+.1f} % |")


def ab_(rho, q):
    return next(r["abstand"] for r in ac_rows if r["rho"] == rho and r["quelle"] == q)


urteil("H-AC1", all(abs(ab_(r, "Poisson")) <= 5 for r in (0.6, 0.8, 0.9)), "Poisson: Abstand " + ", ".join(f"{ab_(r, 'Poisson'):+.1f} %" for r in (0.6, 0.8, 0.9)))
urteil("H-AC2", all(ab_(r, "Einzelfahrplan") > 25 for r in (0.6, 0.8, 0.9)), "Einzelfahrplan: Abstand " + ", ".join(f"{ab_(r, 'Einzelfahrplan'):+.1f} %" for r in (0.6, 0.8, 0.9)))
urteil("H-AC3", all(ab_(r, "Pulk-Fahrplan") > 0 for r in (0.6, 0.8, 0.9)) and ab_(0.8, "Pulk-Fahrplan") > 100 and ab_(0.9, "Pulk-Fahrplan") > 100,
       "Pulk m = 8: Abstand " + ", ".join(f"{ab_(r, 'Pulk-Fahrplan'):+.1f} %" for r in (0.6, 0.8, 0.9)))

p("\n## Urteile gegen die vorab festgelegten Hypothesen\n")
p("| Hypothese | Urteil | Zahl |\n|---|---|---|")
for u in URTEILE:
    p(f"| {u['name']} | {'bestätigt' if u['bestaetigt'] else '**widerlegt**'} | {u['text']} |")

(ROOT / "tools" / "ERGEBNIS.md").write_text("\n".join(OUT) + "\n", encoding="utf-8")
kopf = {"seeds": [SEEDS[0], SEEDS[-1]], "anzahl_seeds": len(SEEDS), "n_ankuenfte": C.N_ANK, "warm": C.WARM, "c": C_STAND, "k": K_STAND,
        "m_grid": list(C.M_GRID), "z_schwelle": C.Z_SCHWELLE}
(ROOT / "qak_tabelle.json").write_text(json.dumps({"kopf": kopf, "haupt": haupt, "k_reihe": k_reihe, "c_reihe": c_reihe, "orakel": orakel, "ac": ac_rows, "urteile": URTEILE},
                                                  ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("\n".join(OUT))
