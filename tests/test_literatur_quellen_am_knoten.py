"""Literaturwerte (ORACLE-PLAYBOOK §5.1). Quellen eingesehen am 2026-12-20 (Seiten der englischsprachigen Wikipedia):

* „M/D/1 queue“, Abschnitt Example: λ = 20 je Stunde, μ = 30 je Stunde, ein Bediener, ρ = 2/3: mittlere Wartezeit in der Schlange Wq = 0,033 Stunden.
  Dieselbe Seite nennt Wq = ρ / (2 μ (1 − ρ)) (Abschnitt Delay).
* „Pollaczek–Khinchine formula“: mittlere Wartezeit in der Schlange W' = (ρ + λ μ Var(S)) / (2 (μ − λ)).
* „M/M/c queue“: Erlang-C-Wahrscheinlichkeit C(c, a) = 1 / (1 + (1 − ρ) c! / (c ρ)^c · Σ_{j<c} (c ρ)^j / j!), a = λ / μ, ρ = λ / (c μ).
Nicht eingesehen (offen): eine Quelle der Allen-Cunneen-Näherung mit der Varianzzahl der Ankünfte; sie hat hier deshalb keinen Literaturtest."""

from math import factorial

import pytest

import qak_theorie as T


def test_md1_beispiel_der_wikipedia_seite():
    lam, mu = 20.0, 30.0
    wq_stunden = T.md1_wq(lam / mu) / mu            # Bedienzeiten mal Bedienzeit 1/μ Stunden
    assert round(wq_stunden, 3) == 0.033


def test_pollaczek_chintschin_in_der_form_der_seite_gleich_unserer_form():
    """Seitenform mit Var(S) = 1 / (k μ²) bei Bedienzeit-Mittel 1/μ; unsere Form misst in Bedienzeiten (μ = 1)."""
    for mu in (1.0, 0.25, 30.0):
        for rho in (0.3, 0.6, 0.9):
            for k in (1, 2, 4, 16):
                lam = rho * mu
                wq_seite = (rho + lam * mu * (1.0 / (k * mu ** 2))) / (2.0 * (mu - lam))
                assert T.pk_wq(rho, k) / mu == pytest.approx(wq_seite)


@pytest.mark.parametrize("c", [1, 2, 3, 4])
@pytest.mark.parametrize("rho", [0.5, 0.8, 0.95])
def test_erlang_c_in_der_form_der_seite(c, rho):
    summe = sum((c * rho) ** j / factorial(j) for j in range(c))
    erlang_c = 1.0 / (1.0 + (1.0 - rho) * factorial(c) / (c * rho) ** c * summe)
    assert T.erlang_c_wq(rho * c, c) == pytest.approx(erlang_c / (c * (1.0 - rho)))
