"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und faehrt jeden Slider an seine Grenzen und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "\u25b6"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    labels = [s.label for s in _fresh_app().slider]
    assert labels, "keine Slider gefunden"
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


def test_standardansicht_zeigt_drei_quellen_und_das_verdikt_des_standardfalls():
    at = _fresh_app()
    assert [m.label for m in at.metric] == ["Poisson", "Einzelfahrplan", "Pulk-Fahrplan (m = 8)"]
    assert any("Der Pulk-Fahrplan mit m = 8 wartet dagegen" in w.value for w in at.warning)
    assert [t.label for t in at.sidebar.select_slider] == ["Streuung der Bedienzeit (Erlang-k)"]
    assert any(e.label == "📐 Mathematische Formulierung" for e in at.expander)


def test_permalink_mit_ungueltigem_k_und_quelle_faellt_auf_den_standard_zurueck():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["k"] = "3"
    at.query_params["quelle"] = "Zug"
    at.query_params["rho"] = "7"
    at.run()
    assert not at.exception
    assert at.sidebar.select_slider(key="k_select").value == 2
    assert at.sidebar.selectbox(key="quelle_select").value == "Pulk-Fahrplan"
    assert at.sidebar.slider(key="rho_slider").value == 0.95
