"""Die vorgerechnete Tabelle (`qak_tabelle.json`, erzeugt von `tools/messreihe.py`, Seeds 14000 bis 14039)."""

import json
from functools import lru_cache
from pathlib import Path

PFAD = Path(__file__).resolve().parent / "qak_tabelle.json"


@lru_cache(maxsize=1)
def tabelle() -> dict:
    return json.loads(PFAD.read_text(encoding="utf-8"))


def m_stern_je_rho() -> list[tuple[float, int | None]]:
    return [(h["rho"], h["m_stern"]) for h in tabelle()["haupt"]]
