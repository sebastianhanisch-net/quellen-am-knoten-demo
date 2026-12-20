"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import qak_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_balken(v: dict):
    """Mittlere Wartezeit und 90-%-Quantil je Quelle nebeneinander (Bedienzeiten)."""
    namen = list(C.QUELLEN)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=namen, y=[v[q]["mittel"] for q in namen], name="Mittel", marker_color=[C.COLOR_QUELLE[q] for q in namen],
                         error_y=dict(type="data", array=[v[q]["se"] for q in namen], visible=True), hovertemplate="%{x}: Mittel %{y:.2f}<extra></extra>"))
    fig.add_trace(go.Bar(x=namen, y=[v[q]["p90"] for q in namen], name="90-%-Quantil", marker_color=[C.COLOR_QUELLE[q] for q in namen], marker_opacity=0.45,
                         hovertemplate="%{x}: p90 %{y:.2f}<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Wartezeit (Bedienzeiten)")
    return _base(fig)


def build_zeitstrahl(fenster: dict, m: int):
    """Ankunftsmuster der drei Quellen im selben Zeitfenster; `fenster`: {Quelle: Ankunftszeiten relativ zum Fensteranfang}."""
    fig = go.Figure()
    for q in C.QUELLEN:
        t = fenster[q]
        name = f"{q} (m = {m})" if q == "Pulk-Fahrplan" else q
        fig.add_trace(go.Scatter(x=list(t), y=[name] * len(t), mode="markers", name=name,
                                 marker=dict(symbol="line-ns", size=22, line=dict(width=2, color=C.COLOR_QUELLE[q]), color=C.COLOR_QUELLE[q]),
                                 hovertemplate="Ankunft bei %{x:.2f}<extra></extra>", showlegend=False))
    fig.update_xaxes(title_text="Zeit seit Fensterbeginn (Bedienzeiten)", range=[0, C.ZEITFENSTER])
    fig.update_yaxes(autorange="reversed")
    return _base(fig, 220)


def build_warten(t, w, quelle: str):
    """Wartezeit jeder Ankunft der gewählten Quelle im Zeitfenster; bei Pulks stehen die Punkte eines Pulks übereinander."""
    fig = go.Figure(go.Scatter(x=list(t), y=list(w), mode="markers", marker=dict(color=C.COLOR_QUELLE[quelle], size=7, opacity=0.8), name=quelle,
                               hovertemplate="Ankunft bei %{x:.2f}: wartet %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title_text="Zeit seit Fensterbeginn (Bedienzeiten)", range=[0, C.ZEITFENSTER])
    fig.update_yaxes(title_text="Wartezeit (Bedienzeiten)", rangemode="tozero")
    return _base(fig, 260)


def build_kurve(kv: dict, m_gewaehlt: int):
    """Wartezeit des Pulk-Fahrplans über die Pulkgröße (Band: ±1 Standardfehler), waagerecht Poisson, senkrecht die kritische Pulkgröße m*."""
    ms = [z["m"] for z in kv["zeilen"]]
    y = [z["mittel"] for z in kv["zeilen"]]
    se = [z["se"] for z in kv["zeilen"]]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ms + ms[::-1], y=[a + b for a, b in zip(y, se)] + [a - b for a, b in zip(y, se)][::-1], fill="toself",
                             fillcolor="rgba(192,80,77,0.18)", line=dict(width=0), hoverinfo="skip", name="± 1 Standardfehler"))
    fig.add_trace(go.Scatter(x=ms, y=y, mode="lines+markers", line=dict(color=C.COLOR_QUELLE["Pulk-Fahrplan"], width=3), name="Pulk-Fahrplan",
                             hovertemplate="m = %{x}: %{y:.2f}<extra></extra>"))
    po = kv["poisson"]["mittel"]
    fig.add_trace(go.Scatter(x=[ms[0], ms[-1]], y=[po, po], mode="lines", line=dict(color=C.COLOR_QUELLE["Poisson"], width=3, dash="dash"), name="Poisson (Zufall)",
                             hovertemplate="Zufall: %{y:.2f}<extra></extra>"))
    if kv["m_stern"] is not None:
        fig.add_vline(x=kv["m_stern"], line=dict(color="#333", width=1, dash="dot"), annotation_text=f"m* = {kv['m_stern']}", annotation_position="top left")
    if m_gewaehlt in ms:
        j = ms.index(m_gewaehlt)
        fig.add_trace(go.Scatter(x=[m_gewaehlt], y=[y[j]], mode="markers", marker=dict(size=14, symbol="diamond-open", line=dict(width=3, color="#333")),
                                 name="Ihre Pulkgröße", hovertemplate="Ihr m = %{x}: %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title_text="Pulkgröße m (Fahrzeuge zur selben Zeit)", tickmode="array", tickvals=ms)
    fig.update_yaxes(title_text="mittlere Wartezeit (Bedienzeiten)", rangemode="tozero")
    return _base(fig, 380)


def build_mstern(paare):
    """Kritische Pulkgröße m* über der Last ρ (vorgerechnete Tabelle, 40 Seeds); `paare`: [(ρ, m*)] ohne unbestimmte."""
    fig = go.Figure(go.Scatter(x=[r for r, _ in paare], y=[m for _, m in paare], mode="lines+markers", line=dict(color=C.COLOR_LINE, width=3),
                               hovertemplate="ρ = %{x}: m* = %{y}<extra></extra>", name="m*"))
    fig.update_xaxes(title_text="Last ρ", tickmode="array", tickvals=[r for r, _ in paare])
    fig.update_yaxes(title_text="kritische Pulkgröße m*", rangemode="tozero")
    return _base(fig, 300)
