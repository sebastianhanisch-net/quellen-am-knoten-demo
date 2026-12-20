"""Der Zufallskern `qak_zufall.py` ist eine unveränderte Kopie von `kai-gesamt-demo/tk_zufall.py` (SplitMix64, ln aus Grundrechenarten): Prüfsumme und Handwerte.

Die Prüfsumme steht hier fest; die Kopie darf nicht geändert werden (eine Korrektur gehört in die Quelle und in alle Kopien in einer Welle). Zeilenenden werden vor dem Vergleich vereinheitlicht (Windows-Checkout: CRLF)."""

import hashlib
from pathlib import Path

import numpy as np

import qak_zufall as z

ROOT = Path(__file__).resolve().parent.parent
SUMME = "fcecb9432a68301e6251eb9aaa41041215e9a42d2e6faf6342d3b2a8dea48cd2"


def test_kopie_ist_unveraendert():
    inhalt = (ROOT / "qak_zufall.py").read_bytes().decode("utf-8").replace("\r\n", "\n")
    assert hashlib.sha256(inhalt.encode("utf-8")).hexdigest() == SUMME


def test_kopie_gleich_quelle_wenn_vorhanden():
    quelle = ROOT.parent / "kai-gesamt-demo" / "tk_zufall.py"
    if not quelle.exists():
        return
    assert quelle.read_bytes().replace(b"\r\n", b"\n") == (ROOT / "qak_zufall.py").read_bytes().replace(b"\r\n", b"\n")


def test_splitmix64_bekannter_erster_wert_fuer_zustand_0():
    """Erste Ausgabe von SplitMix64 mit Zustand 0 (Referenzimplementierung von Vigna, bekannt als 0xE220A8397B1DCDAF)."""
    assert z.splitmix_erste(0) == 0xE220A8397B1DCDAF


def test_gleichverteilte_liegen_in_0_1_und_ln_ist_genau_genug():
    u = z.gleichverteilt(z.strom_zustand(14000, 1, 0), 10000)
    assert u.min() >= 0.0 and u.max() < 1.0 and abs(u.mean() - 0.5) < 0.02
    x = np.array([0.1, 0.5, 1.0, 2.0, 10.0])
    assert np.allclose(z.ln(x), np.log(x), rtol=1e-14, atol=1e-15)
