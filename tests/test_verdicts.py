"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier."""

import qak_evaluation as ev


def m(mittel, se=0.01):
    return {"mittel": mittel, "se": se}


def test_pulk_schlechter_als_zufall_ist_eine_warnung_mit_beiden_prozentzahlen():
    kind, text = ev.verdict_quelle(m(1.00), m(0.25), m(1.50), 8)          # Einzel 75 % weniger, Pulk 50 % mehr
    assert kind == "warning"
    assert "**75 % weniger**" in text and "m = 8" in text and "**50 % mehr**" in text


def test_pulk_besser_als_zufall_ist_ein_erfolg():
    kind, text = ev.verdict_quelle(m(3.00), m(1.00), m(2.25), 8)           # Einzel 67 % weniger, Pulk 25 % weniger
    assert kind == "success"
    assert "**67 % weniger**" in text and "**25 % weniger**" in text


def test_pulk_im_rauschen_ist_kein_sicherer_unterschied():
    kind, text = ev.verdict_quelle(m(1.00, 0.1), m(0.5, 0.1), m(1.2, 0.1), 5)   # Differenz 0,2 < 2 * hypot(0,1; 0,1) = 0,283
    assert kind == "info" and "kein sicherer Unterschied" in text and "m = 5" in text


def test_schwelle_ist_inklusive_bei_genau_2_standardfehlern():
    # a - b = 0,2 und 2 * hypot(0,1, 0,1) = 0,2828 ...: knapp unter der Schwelle
    assert not ev.schlechter(m(1.2, 0.1), m(1.0, 0.1))
    assert ev.schlechter(m(1.3, 0.1), m(1.0, 0.1))                         # 0,3 > 0,2828
    assert ev.schlechter(m(1.6, 0.0), m(1.0, 0.0))                         # ohne Streuung entscheidet jede Differenz > 0


def test_einzelfahrplan_schlechter_als_zufall_wird_benannt():
    kind, text = ev.verdict_quelle(m(1.00), m(1.20), m(2.00), 4)
    assert "**20 % mehr**" in text and kind == "warning"


def test_poisson_ohne_warten_hat_keinen_prozentvergleich():
    kind, text = ev.verdict_quelle(m(0.0), m(0.0), m(0.0), 3)
    assert kind == "info" and "praktisch gar nicht" in text


def test_verdikt_kurve_mit_und_ohne_m_stern():
    kind, text = ev.verdict_kurve(8, 5, 0.8)
    assert kind == "info" and "m\\* = 8" in text and "ρ = 0,80" in text and "darunter" in text
    assert "auf oder darüber" in ev.verdict_kurve(8, 8, 0.8)[1]
    assert "auf oder darüber" in ev.verdict_kurve(4, 12, 0.5)[1]
    kind, text = ev.verdict_kurve(None, 8, 0.9)
    assert "jenseits der Kurve" in text and "m bis 16" in text


def test_verdikt_formel_nennt_den_abstand_je_quelle_und_den_fall_ohne_messung():
    zeilen = [{"quelle": "Poisson", "abstand": -3.4}, {"quelle": "Einzelfahrplan", "abstand": 41.5}, {"quelle": "Pulk-Fahrplan", "abstand": None}]
    kind, text = ev.verdict_formel(zeilen)
    assert kind == "info"
    assert "Poisson: -3 %" in text and "Einzelfahrplan: +42 %" in text and "Pulk-Fahrplan: kein relativer Abstand" in text
