"""Quellen am Knoten - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Knoten mit c Bedienern bei gleicher Tagesmenge, aber anderer Quelle der Ankünfte: Zufall (Poisson), pünktlicher Einzelfahrplan, Pulk-Fahrplan.
Alle Anlagenwerte sind angenommen. Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import qak_constants as C
import qak_evaluation as E
import qak_precomputed as PRE
import qak_szene as SZ
from qak_evaluation import Settings
from qak_layout import dunkles_design, kopf_css
from qak_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from qak_visualization import build_balken, build_kurve, build_mstern, build_warten, build_zeitstrahl

st.set_page_config(page_title="Quellen am Knoten – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _vergleich(rho, c, k, m, seed):
    return E.vergleich(Settings(rho, c, k, m, seed), E.seeds_von(seed))


@st.cache_data(show_spinner=False)
def _kurve(rho, c, k, seed):
    return E.kurve(rho, c, k, E.seeds_von(seed))


@st.cache_data(show_spinner=False)
def _fenster(rho, c, k, m, seed):
    return E.zeitfenster(Settings(rho, c, k, m, seed))


@st.cache_data(show_spinner=False)
def _szene(rho, c, k, m, seed, quelle):
    return SZ.szene_live(rho, c, k, m, seed, quelle)


def _num(x: float) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.2f}".replace(".", ",")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in qak_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🚏 Quellen am Knoten")
st.markdown(
    """
Ein **Knoten** (Gate, Kai, Sortieranlage) bedient Fahrzeuge der Reihe nach mit **c Bedienern**. Die **Tagesmenge ist immer dieselbe**; verändert wird nur, **woher die Ankünfte kommen**:
zufällig (**Poisson**), pünktlich im Takt (**Einzelfahrplan**) oder als **Pulks**, bei denen *m* Fahrzeuge zugleich eintreffen (**Pulk-Fahrplan**). Die Frage: Wie lange warten die Fahrzeuge,
und **ab welcher Pulkgröße m\\*** ist ein Fahrplan schlechter als der Zufall?

**Abgrenzung:** `mg1-kingman-demo` fragt nach der Wartezeit gegen Streuungszahlen (Kingman, Allen-Cunneen); hier steht die Streuung der Ankünfte nicht als Zahl (ca²) am Regler, sondern als **Quellen mit Namen** (Fahrplan, Pulk); die Streuung der Bedienung steuert der Regler k.
`gate-demo` vergleicht Terminsystem und freie Anfahrt über Stoßzeiten; hier ist die **Last gleichbleibend** und die Quelle abstrakt. Pulk-Ankünfte sind als Modell mit zufälligen Pulks (Batch-Ankünfte) bekannt, hier kommen die Pulks pünktlich im Takt:
gezeigt wird die Kurve über Pulkgröße und Last in diesem Modell, mit Gegenprobe gegen Formeln. **Alle Anlagenwerte sind angenommen**, nichts ist an einer Anlage gemessen.

Weiter unten: die **Kurve Wartezeit gegen Pulkgröße**, die **Gegenprobe mit Formeln**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert der Knoten", expanded=True):
    st.markdown(
        """
1. **Last ρ:** Bei c Bedienern kommen im Mittel ρ · c Fahrzeuge je Bedienzeit an (ρ = 0,8: Die Bediener sind zu 80 % ausgelastet). Alle drei Quellen haben **dieselbe mittlere Rate**.
2. **Drei Quellen:** *Poisson* – die Abstände zwischen den Ankünften sind zufällig. *Einzelfahrplan* – genau alle 1 / (ρ · c) Bedienzeiten ein Fahrzeug. *Pulk-Fahrplan* – alle m / (ρ · c) Bedienzeiten
   kommen m Fahrzeuge **gleichzeitig**.
3. **Bedienung:** Jedes Fahrzeug braucht eine Bedienzeit mit Mittel 1 und Streuung nach Erlang-k (k = 1 sehr streuend, k = 16 fast fest). Es wird der Reihe nach bedient (FIFO), der Warteraum ist unbegrenzt.
4. **Vergleich:** Alle drei Quellen treffen auf **dieselben Bedienzeiten** (gleicher Zufalls-Seed); gemessen wird die mittlere Wartezeit und das 90-%-Quantil, gemittelt über wenige Läufe mit aufeinanderfolgenden Seeds (die Zahl steht über den Ergebnissen).
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Knoten**")
    rho = st.slider("Last ρ", *bounds("rho_slider"), step=0.05, key="rho_slider", help="Auslastung je Bediener: Ankunftsrate geteilt durch die Bedienrate aller Bediener. Gleich für alle Quellen.")
    c = st.slider("Bediener c", *bounds("c_slider"), key="c_slider", help="Wie viele gleiche Bediener es gibt (eine gemeinsame Schlange).")
    k = st.select_slider("Streuung der Bedienzeit (Erlang-k)", options=C.K_CHOICES, key="k_select",
                         help="k = 1: exponentiell, sehr streuend. k = 16: fast feste Bedienzeit. Mittel immer 1 Bedienzeit.")
    st.markdown("**Quellen**")
    m = st.slider("Pulkgröße m", *bounds("m_slider"), key="m_slider", help="Wie viele Fahrzeuge des Pulk-Fahrplans zur selben Zeit eintreffen. m = 1 ist der Einzelfahrplan.")
    quelle = st.selectbox("Quelle im Zeitstrahl", C.QUELLEN, key="quelle_select", help="Für welche Quelle die Wartezeit jeder einzelnen Ankunft im Zeitfenster gezeigt wird; in der Draufsicht steht sie neben Poisson (ist Poisson gewählt, daneben der Pulk-Fahrplan).")
    st.markdown("**Anzeige**")
    minuten = st.slider("Bedienzeit in Minuten (nur Umrechnung)", *bounds("min_slider"), key="min_slider",
                        help="Rechnet die Wartezeiten in Minuten um. Ausgedachter Wert; er ändert keine Rechnung.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neuen Seed würfeln", width="stretch", on_click=randomize_seed)

sync_query_params({"rho_slider": rho, "c_slider": int(c), "k_select": int(k), "m_slider": int(m), "quelle_select": quelle, "min_slider": int(minuten), "seed_input": int(seed)})

s = Settings(float(rho), int(c), int(k), int(m), int(seed), quelle, int(minuten))
v = _vergleich(s.rho, s.c, s.k, s.m, s.seed)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis: dieselbe Tagesmenge, drei Quellen")
st.caption(f"Mittlere Wartezeit in Bedienzeiten, Mittel über {C.LIVE_SEEDS} Läufe (Seeds {s.seed} bis {s.seed + C.LIVE_SEEDS - 1}, je {C.N_ANK} Ankünfte, die ersten {C.WARM} nicht gewertet); "
           f"darunter das 90-%-Quantil. Bei einer Bedienzeit von {s.minuten} Minuten (ausgedachter Wert): Mittel in Minuten in Klammern.")
cols = st.columns(3)
po = v["Poisson"]["mittel"]
for col, q in zip(cols, C.QUELLEN):
    d = v[q]
    titel = f"{q} (m = {s.m})" if q == "Pulk-Fahrplan" else q
    # Delta immer als „mein Wert minus Referenz“; die Farbe regelt delta_color="inverse" (Vorzeichen-Falle, DEMO-PLAYBOOK §2).
    if q == "Poisson":
        col.metric(titel, f"{_num(d['mittel'])} ({_num(d['mittel'] * s.minuten)} min)", delta="Referenz", delta_color="off")
    else:
        col.metric(titel, f"{_num(d['mittel'])} ({_num(d['mittel'] * s.minuten)} min)", delta=f"{d['mittel'] - po:+.2f} gegen Zufall".replace(".", ","), delta_color="inverse")
    col.caption(f"90-%-Quantil: {_num(d['p90'])} · Standardfehler des Mittels: {_num(d['se'])}")
st.plotly_chart(build_balken(v), width="stretch", key="balken_chart")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Schlägt der Fahrplan den Zufall?")
kind, text = E.verdict_quelle(v["Poisson"], v["Einzelfahrplan"], v["Pulk-Fahrplan"], s.m)
getattr(st, kind)(text)

st.subheader("⏱️ Ein Blick in den Lauf: Ankunftsmuster und Wartezeiten")
f = _fenster(s.rho, s.c, s.k, s.m, s.seed)
st.caption(f"Die ersten {C.ZEITFENSTER:.0f} Bedienzeiten nach dem Einschwingen, Seed {s.seed}. Oben die Ankünfte der drei Quellen (je Strich eine Ankunft, ein Pulk ist ein dicker Strich); unten die Wartezeit jeder Ankunft der Quelle „{s.quelle}“.")
st.plotly_chart(build_zeitstrahl({q: f[q]["t"] for q in C.QUELLEN}, s.m), width="stretch", key="zeit_chart")
st.plotly_chart(build_warten(f[s.quelle]["t"], f[s.quelle]["w"], s.quelle), width="stretch", key="warten_chart")

st.markdown("---")

# --- Draufsicht ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🗺️ Draufsicht: der Knoten zum Anschauen")
q_links, q_rechts = SZ.felder_quellen(s.quelle)
st.caption(
    f"Links die Quelle, in der Mitte die Warteschlange, rechts die {s.c} Bediener; jeder Punkt ein Fahrzeug, die Farbe zeigt die bisherige Wartezeit. Zu sehen sind {SZ.SZENE_DAUER} Ticks "
    f"(je Tick eine Zehntel Bedienzeit, also {SZ.SZENE_DAUER // SZ.TICKS_JE_ZEIT} Bedienzeiten) mit Seed {s.seed}, nebeneinander „{q_links}“ und „{q_rechts}“ mit derselben mittleren Ankunftsrate und derselben Folge von Bedienzeiten (je Fahrzeugnummer); die Zahl der Ankünfte im Ausschnitt kann sich unterscheiden. "
    "Die Draufsicht spielt den Lauf des Kerns ab, gerundet auf Zehntel Bedienzeiten; ihre Zähler gelten nur für diesen Ausschnitt und können weit von den Mittelwerten oben liegen."
)
st.iframe(SZ.seite([(q, _szene(s.rho, s.c, s.k, s.m, s.seed, q)) for q in (q_links, q_rechts)], dunkles_design()), height="content")

st.markdown("---")

# --- Experiment 1--------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Wartezeit gegen Pulkgröße, und die kritische Pulkgröße m*")
kv = _kurve(s.rho, s.c, s.k, s.seed)
st.caption(f"Mit Ihren Einstellungen (ρ = {_num(s.rho)}, c = {s.c}, k = {s.k}); je Punkt {C.LIVE_SEEDS} Läufe mit den Seeds {s.seed} bis {s.seed + C.LIVE_SEEDS - 1}. "
           f"m* = kleinste Pulkgröße des Gitters, die mindestens {C.Z_SCHWELLE:.0f} Standardfehler länger wartet als Poisson. Bei nur {C.LIVE_SEEDS} Läufen kann m* um ein Gitterfeld schwanken; bei hoher Last (ρ = 0,9) findet sich mit anderen Seeds öfter gar kein m* im Gitter.")
st.plotly_chart(build_kurve(kv, s.m), width="stretch", key="kurve_chart")
kind, text = E.verdict_kurve(kv["m_stern"], s.m, s.rho)
getattr(st, kind)(text)

tab = PRE.tabelle()
kopf = tab["kopf"]
st.markdown(f"**Vorgerechnet: m\\* wächst mit der Last** (c = {kopf['c']}, Erlang-{kopf['k']}-Bedienung, Mittel über {kopf['anzahl_seeds']} Seeds {kopf['seeds'][0]} bis {kopf['seeds'][1]}, "
            f"je {kopf['n_ankuenfte']} Ankünfte; der Live-Lauf oben rechnet nur {C.LIVE_SEEDS}).")
paare = [(r, m_) for r, m_ in PRE.m_stern_je_rho() if m_ is not None]
st.plotly_chart(build_mstern(paare), width="stretch", key="mstern_chart")
rows = []
for h in tab["haupt"]:
    z1 = next(z for z in h["zeilen"] if z["m"] == 1)
    z8 = next(z for z in h["zeilen"] if z["m"] == 8)
    rows.append({"ρ": h["rho"], "Poisson": round(h["poisson"]["mittel"], 2), "Einzelfahrplan (m = 1)": round(z1["mittel"], 2), "Pulk m = 8": round(z8["mittel"], 2), "m*": h["m_stern"]})
st.dataframe(rows, hide_index=True, width="stretch")
st.caption("Mittlere Wartezeit in Bedienzeiten. Erwartung und Schwellen standen vor der Messung in `tools/HYPOTHESEN.md`; die vollständige Tabelle steht in `tools/ERGEBNIS.md` im Repository.")

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Gegenprobe mit Formeln – wo die Näherung trägt und wo nicht")
zeilen = E.formel_tabelle(s, v)
st.caption("Allen-Cunneen: Wartezeit von M/M/c mal (ca² + cs²) / 2, mit cs² = 1 / k und ca² = Varianzzahl der Zwischenankunftszeiten (Poisson 1, Einzelfahrplan 0, Pulk m − 1). "
           "Abstand = (Formel − Messung) / Messung. Exakt ist hier die Formel nur für die Zufalls-Quelle bei c = 1 (Pollaczek-Chintschin) oder k = 1 (Erlang C).")
tab2 = []
for z in zeilen:
    tab2.append({"Quelle": z["quelle"] + (f" (m = {z['m']})" if z["quelle"] == "Pulk-Fahrplan" else ""), "ca²": z["ca2"], "Messung": round(z["messung"], 3), "Standardfehler": round(z["se"], 3),
                 "Allen-Cunneen": round(z["ac"], 3), "Abstand (%)": None if z["abstand"] is None else round(z["abstand"], 1),
                 "exakt (nur Poisson)": None if z["exakt"] is None else round(z["exakt"], 3)})
st.dataframe(tab2, hide_index=True, width="stretch")
kind, text = E.verdict_formel(zeilen)
getattr(st, kind)(text)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was sie bedeutet | Wer setzt an |
|---|---|---|
| **Alle Anlagenwerte angenommen** | Last, Bedienerzahl und Streuung sind Reglerwerte; nichts stammt von einer Anlage. Die Minutenangabe rechnet nur um. | – |
| **Fahrpläne sind pünktlich** | Keine Verspätung; ein Pulk trifft auf die Sekunde zugleich ein. | Verspätung ist ein eigenes Stück der Netz-Reihe (noch nicht veröffentlicht). |
| **Die Quelle hängt nicht vom Knoten ab** | Wer wartet, bremst die nächsten Fahrzeuge nicht; die Ankunftsrate bleibt fest (offenes Modell). | Flotte statt Strom: eigenes Stück der Netz-Reihe (noch nicht veröffentlicht). |
| **Eine Quelle je Knoten** | Es gibt entweder Zufall, einen Einzelfahrplan oder einen Pulk-Fahrplan, nie eine Mischung. | Zwei Quellen an einem Knoten: eigenes Stück der Netz-Reihe (noch nicht veröffentlicht). |
| **Pulks sind gleichzeitig** | Gestaffelte Pulks (Abstand im Pulk) sind bewusst nicht umgesetzt. | – |
| **Gleichbleibende Last** | Kein Tagesgang, keine Stoßzeit; gemessen wird nach dem Einschwingen. | `time-varying-arrivals-demo`, `gate-demo` |
| **Einfacher Knoten** | Gleiche Bediener, FIFO, unbegrenzter Warteraum, keine Blockierung, Bedienzeit nach Erlang-k. | Terminal- und Drehkreuz-Demos der Logistik-Simulation |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben und gesucht.** Gegeben: Last $\rho$, Bedienerzahl $c$, Erlang-$k$-Bedienzeit $S$ (Mittel 1, Varianz $1/k$), eine Quelle von Ankunftszeiten $a_1 \le a_2 \le \dots$ mit Rate $\lambda = \rho c$.
Gesucht: die Wartezeit $W_n$ jedes Fahrzeugs und ihr Mittel, je Quelle und Pulkgröße.

| Symbol | Bedeutung |
|---|---|
| $\rho$ | Last je Bediener, $\lambda / c$ bei Bedienzeit-Mittel 1 |
| $c$, $k$ | Zahl der Bediener; Form der Erlang-Bedienzeit |
| $\lambda$ | mittlere Ankunftsrate je Bedienzeit |
| $m$ | Pulkgröße: Fahrzeuge zur selben Zeit |
| $c_a^2$, $c_s^2$ | Varianzzahl der Zwischenankunftszeiten bzw. der Bedienzeit ($c_s^2 = 1/k$) |
| $m^*$ | kleinste Pulkgröße des Gitters, die mindestens 2 Standardfehler länger wartet als Poisson |

**Der Knoten.** Jeder Bediener $j$ hat eine Freizeit $f_j$ (zu Beginn 0). Fahrzeug $n$ wählt den Bediener mit der kleinsten Freizeit, beginnt bei $b_n = \max(a_n, \min_j f_j)$, wartet $W_n = b_n - a_n$,
und setzt $f_j = b_n + S_n$ für diesen Bediener.

**Quellen.** Poisson: $a_n$ ist die Summe von $n$ Exponentiellen mit Mittel $1/\lambda$. Fahrplan mit Pulkgröße $m$: $a_n = (\lfloor (n-1)/m \rfloor + 1) \cdot m / \lambda$ mit Zählung ab $n = 1$ (der Einzelfahrplan ist $m = 1$).
Die Zwischenankunftszeiten eines Pulk-Fahrplans sind 0 (in $m-1$ von $m$ Fällen) oder $m/\lambda$ (in einem von $m$ Fällen): Mittel $1/\lambda$, zweites Moment $m/\lambda^2$, also $c_a^2 = m - 1$; beim Einzelfahrplan $c_a^2 = 0$.

**Exakte Formeln (nur Poisson-Quelle).** Erlang C für $M/M/c$: $W_q = C(c, \lambda) / (c - \lambda)$ mit $C = \dfrac{\frac{a^c}{c!}\frac{1}{1-\rho}}{\sum_{j<c} \frac{a^j}{j!} + \frac{a^c}{c!}\frac{1}{1-\rho}}$, $a = \lambda$.
Pollaczek-Chintschin für $c = 1$: $W_q = \dfrac{\rho\,(1 + c_s^2)}{2\,(1-\rho)}$; mit fester Bedienzeit ($M/D/1$): $W_q = \dfrac{\rho}{2(1-\rho)}$.

**Näherung (Allen-Cunneen, Zwei-Momente).** $W_q \approx W_q(M/M/c)\cdot\dfrac{c_a^2 + c_s^2}{2}$. Für Fahrpläne wird sie hier nur mechanisch angewandt, um ihren Abstand zur Messung zu zeigen.

**Literatur** (Formeln anhand der Seiten geprüft, Stand 2026-12-20): Pollaczek-Chintschin-Formel, M/D/1-Warteschlange und M/M/c-Warteschlange in der englischsprachigen Wikipedia (Seiten „Pollaczek–Khinchine formula“, „M/D/1 queue“, „M/M/c queue“).
Die Form der Allen-Cunneen-Näherung mit $c_a^2$ wurde an keiner Quelle eingesehen (offen); die Seite „M/G/k queue“ nennt nur die Form mit $c_s^2$ bei Poisson-Quelle.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
