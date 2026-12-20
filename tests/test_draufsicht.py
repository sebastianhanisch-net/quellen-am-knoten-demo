"""Draufsicht (`qak_draufsicht.html`, gebaut mit `qak_szene.seite`): die Seite ist selbstgenügend (keine Bibliothek, keine Adresse), die Szene lässt sich ohne Fehler im Datenblock
einbetten, das Skript wird mit Node gegen eine unabhängige Zählung aus den Rohfeldern der Szene und gegen ein nachgebautes document/window geprüft (überspringt sich ohne Node),
und die App bettet die Draufsicht mit der Szene zu den Reglern der Seitenleiste ein."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import streamlit
from streamlit.testing.v1 import AppTest

import qak_constants as C
import qak_szene as Z

NODE = shutil.which("node")
DEMO = Path(__file__).resolve().parent.parent
VORLAGE = (DEMO / "qak_draufsicht.html").read_text(encoding="utf-8")
NACHRICHT = "streamlit:iframe:setSize"
APP_PFAD = str(DEMO / "app.py")
PRUEFER = Path(__file__).with_name("draufsicht_pruefen.js")
TIMEOUT = 300


def _szene(**kw):
    args = dict(rho=0.8, c=2, k=2, m=8, seed=14000, quelle="Pulk-Fahrplan")
    args.update(kw)
    return Z.szene_live(**args)


def _block(seite, id_):
    return re.search(r'<script id="%s"[^>]*>(.*?)</script>' % id_, seite, flags=re.S).group(1)


def _node(seite_text, tmp_path):
    seite = tmp_path / "seite.html"
    seite.write_text(seite_text, encoding="utf-8")
    return subprocess.run([NODE, str(PRUEFER), str(seite)], capture_output=True, text=True, encoding="utf-8", timeout=300)


# ---------------------------------------------------------------- Seite
def test_seite_ist_selbstgenuegend_ohne_bibliothek_und_ohne_adresse():
    seite = Z.seite([("Test", _szene())], False)
    for text in (VORLAGE, seite):
        assert not re.search(r"https?:|//[a-z]|src\s*=|href\s*=|<link|<img|<iframe|<object|<embed|@import|url\(|import\(|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|eval\(", text, flags=re.I)
        assert text.count("<script") == 3 and text.count("</script>") == 3 and text.count("<style>") == 1
    assert "__DATEN__" not in seite and VORLAGE.count("__DATEN__") == 1


def test_szene_ist_ohne_fehler_im_datenblock_einbettbar():
    """Ein Titel mit `</script>` oder `<!--` beendet den Block nicht: `<` steht als JSON-Escape; der Block liest sich verlustfrei zurück."""
    sz = _szene()
    boeser = '</script><script>alert(1)</script><!-- & "x"  '
    seite = Z.seite([(boeser, sz)], True)
    assert seite.count("</script>") == 3 and "<!--" not in _block(seite, "daten") and "<" not in _block(seite, "daten")
    daten = json.loads(_block(seite, "daten"))
    assert daten["dunkel"] is True and daten["felder"][0]["titel"] == boeser and daten["felder"][0]["szene"] == sz
    zwei = json.loads(_block(Z.seite([("A", sz), ("B", _szene(quelle="Poisson"))], False), "daten"))
    assert [f["titel"] for f in zwei["felder"]] == ["A", "B"] and zwei["dunkel"] is False


def test_seite_meldet_ihre_hoehe_mit_der_nachricht_die_streamlit_versteht():
    assert NACHRICHT in VORLAGE
    dateien = list((Path(streamlit.__file__).parent / "static" / "static" / "js").glob("IFrame*.js"))
    assert dateien and any(NACHRICHT in d.read_text(encoding="utf-8") for d in dateien)


def test_hell_und_dunkel_reduzierte_bewegung_und_tastatur_stehen_in_der_seite():
    assert "html.dunkel" in VORLAGE and 'classList.add("dunkel")' in VORLAGE and "prefers-reduced-motion: reduce" in VORLAGE
    for taste in ("ArrowLeft", "ArrowRight", "Home", "End", "Space", "keydown"):
        assert taste in VORLAGE, taste
    for knopf in ("b-anfang", "b-zurueck", "b-spiel", "b-vor", "tempo", "regler", "felder", "legende"):
        assert 'id="%s"' % knopf in VORLAGE, knopf
    assert 'aria-live="off"' in VORLAGE and "sr-only" in VORLAGE and "tabindex" in VORLAGE
    assert not re.search(r"(?<!Zufalls-)Seeds?\b", VORLAGE)
    assert not re.search(r"(trägt|tragen|Saatwert|Schwanz)", VORLAGE, flags=re.I)


def test_nicht_nur_farbe_traegt_die_aussage():
    """Wartezeit steht auch als Zahl (Zähler, Text „längste Wartezeit“), Bediener belegt/frei mit Beschriftung und Fahrzeugnummer, neue Fahrzeuge mit Ring und „+n“."""
    for text in ("längste Wartezeit", "Warteschlange: ", "Bediener ", "frei", '"Fz "', "weitere", "gerade da"):
        assert text in VORLAGE, text
    assert "pal.flash" in VORLAGE and "WARTE_VOLL" in VORLAGE


def test_dunkel_und_hell_haben_dieselben_palettenfelder():
    hell = re.search(r"return dunkel \? \{(.*?)\} : \{(.*?)\};", VORLAGE, flags=re.S)
    felder_d = set(re.findall(r"(\w+):", hell.group(1)))
    felder_h = set(re.findall(r"(\w+):", hell.group(2)))
    assert felder_d == felder_h and {"bg", "kurz", "lang", "flash", "bediener", "frei", "cursor"} <= felder_d


# ---------------------------------------------------------------- Skript mit Node
SZENEN = [
    ("standard", [("Pulk", dict())]),
    ("poisson_c1", [("Poisson", dict(quelle="Poisson", c=1, k=1, rho=0.9))]),
    ("c4_hohe_last", [("Pulk", dict(c=4, rho=0.95, m=16, seed=14002, k=16))]),
    ("einzel_niedrige_last", [("Einzel", dict(quelle="Einzelfahrplan", rho=0.5, seed=14005))]),
]


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
@pytest.mark.parametrize("name,felder", SZENEN, ids=[n for n, _ in SZENEN])
def test_skript_der_draufsicht(tmp_path, name, felder):
    lauf = _node(Z.seite([(t, _szene(**kw)) for t, kw in felder], name == "c4_hohe_last"), tmp_path)
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert "Fehler: 0" in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_skript_mit_zwei_feldern_und_dunklem_design(tmp_path):
    lauf = _node(Z.seite([("Poisson", _szene(quelle="Poisson")), ("Pulk-Fahrplan", _szene())], True), tmp_path)
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert "Fehler: 0" in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_eine_verfaelschte_szene(tmp_path):
    """Negativkontrolle: stimmt der Verlauf der Schlangenlänge nicht mit den Fahrzeugen überein, schlägt die JS-Prüfung an (sie prüft also wirklich)."""
    sz = _szene()
    sz["schlange"][100] += 1
    lauf = _node(Z.seite([("kaputt", sz)], False), tmp_path)
    assert lauf.returncode != 0 and "Verlauf der Szene" in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_findet_einen_falschen_zaehler_in_der_summe(tmp_path):
    sz = _szene()
    sz["summe"]["gestartet"] += 1
    lauf = _node(Z.seite([("kaputt", sz)], False), tmp_path)
    assert lauf.returncode != 0 and "Zähler am Ende" in lauf.stdout


# ---------------------------------------------------------------- Einbindung in die App
def _iframes(at):
    return [e for e in at.main if e.type == "iframe"]


def _iframe_daten(at):
    rahmen = _iframes(at)
    assert len(rahmen) == 1
    return json.loads(_block(rahmen[0].proto.srcdoc, "daten"))


def test_app_bettet_die_draufsicht_mit_dem_lauf_der_seitenleiste_ein():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    daten = _iframe_daten(at)
    assert [f["titel"] for f in daten["felder"]] == ["Poisson", C.DEFAULT_QUELLE] == ["Poisson", "Pulk-Fahrplan"]
    links, rechts = daten["felder"]
    for feld in (links, rechts):
        sz = feld["szene"]
        assert (sz["kopf"]["rho"], sz["kopf"]["c"], sz["kopf"]["k"], sz["kopf"]["seed"]) == (0.8, 2, 2, C.DEFAULT_SEED)
        assert sz == Z.szene_live(0.8, 2, 2, 8, C.DEFAULT_SEED, feld["titel"])
        assert sz["bis"] - sz["von"] == Z.SZENE_DAUER
    assert daten["dunkel"] is False
    texte = " ".join(c.value for c in at.caption)
    assert "Die Draufsicht spielt den Lauf des Kerns ab" in texte and "gelten nur für diesen Ausschnitt und können weit von den Mittelwerten oben liegen" in texte
    assert "derselben Folge von Bedienzeiten" in texte and "Tagesmenge" not in texte
    assert any("Draufsicht" in s.value for s in at.subheader)


def test_app_zeigt_nach_einem_reglerwechsel_den_neuen_lauf_und_die_gewaehlte_quelle():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    at.select_slider(key="k_select").set_value(16)
    at.slider(key="c_slider").set_value(3)
    at.selectbox(key="quelle_select").set_value("Pulk-Fahrplan")
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    daten = _iframe_daten(at)
    assert [f["titel"] for f in daten["felder"]] == ["Poisson", "Pulk-Fahrplan"]
    assert all((f["szene"]["kopf"]["k"], f["szene"]["kopf"]["c"]) == (16, 3) for f in daten["felder"])
    assert [f["szene"]["kopf"]["m"] for f in daten["felder"]] == [None, 8]


def test_app_stellt_der_gewaehlten_quelle_poisson_gegenueber_und_bei_poisson_den_pulk():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    at.selectbox(key="quelle_select").set_value("Einzelfahrplan")
    at.run(timeout=TIMEOUT)
    assert [f["titel"] for f in _iframe_daten(at)["felder"]] == ["Poisson", "Einzelfahrplan"]
    at.selectbox(key="quelle_select").set_value("Poisson")
    at.run(timeout=TIMEOUT)
    assert [f["titel"] for f in _iframe_daten(at)["felder"]] == ["Poisson", "Pulk-Fahrplan"]
    assert Z.felder_quellen("Poisson") == ("Poisson", "Pulk-Fahrplan") and Z.felder_quellen("Einzelfahrplan") == ("Poisson", "Einzelfahrplan")


def test_requirements_verlangt_die_streamlit_version_mit_st_iframe():
    zeilen = (DEMO / "requirements.txt").read_text(encoding="utf-8").splitlines()
    ver = [z for z in zeilen if z.lower().startswith("streamlit")]
    assert ver and re.fullmatch(r"streamlit>=1\.(6[4-9]|[7-9]\d)", ver[0].strip()), ver
