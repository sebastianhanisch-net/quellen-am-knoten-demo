"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen; die Aussage jedes Presets steht in `PRESET_HELP` und wird hier gemessen."""

import qak_constants as C
import qak_evaluation as E
import qak_presets as P


def _settings(name):
    return E.Settings(**{**{"rho": C.DEFAULT_RHO, "c": C.DEFAULT_C, "k": C.DEFAULT_K, "m": C.DEFAULT_M, "seed": C.DEFAULT_SEED}, **C.PRESETS[name]})


def test_every_preset_has_help():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    assert all(C.PRESET_HELP[n] for n in C.PRESETS)


def test_preset_keys_are_known_and_values_inside_the_bounds():
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        for key, wert in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            if spec.choices is not None:
                assert wert in spec.choices, (name, key)
            else:
                assert spec.lo <= wert <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS["Standardfall (Voreinstellung)"] == {}
    assert _settings("Standardfall (Voreinstellung)") == E.Settings()


def test_setting_specs_cover_every_preset_target():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_default_seed_is_the_first_of_the_measured_seeds_and_live_seeds_are_a_prefix_of_them():
    assert C.DEFAULT_SEED == C.MESS_SEEDS[0]
    assert E.seeds_von(C.DEFAULT_SEED) == C.MESS_SEEDS[: C.LIVE_SEEDS]


def test_preset_aussagen_stimmen_mit_der_messung_der_live_laeufe_ueberein():
    """Standard: Pulk 8 wartet länger als Zufall; ρ = 0,5 mit m = 4 ebenso; ρ = 0,9 mit m = 8: der Pulk wartet weniger; M/M/1: Poisson ≈ 4; k = 16: Poisson kürzer, Pulk < 10 % Änderung."""
    def v(name):
        s = _settings(name)
        return s, E.vergleich(s, E.seeds_von(s.seed))
    for name, art in (("Standardfall (Voreinstellung)", "warning"), ("Niedrige Last (ρ = 0,5)", "warning"), ("Hohe Last: der Pulk gewinnt noch (ρ = 0,9)", "success")):
        s, r = v(name)
        assert E.verdict_quelle(r["Poisson"], r["Einzelfahrplan"], r["Pulk-Fahrplan"], s.m)[0] == art, name
    s, r = v("Ein Bediener, exponentielle Bedienung")
    assert abs(r["Poisson"]["mittel"] - 4.0) <= 3 * r["Poisson"]["se"]
    _, std = v("Standardfall (Voreinstellung)")
    _, fest = v("Fast feste Bedienzeit (k = 16)")
    assert fest["Poisson"]["mittel"] < std["Poisson"]["mittel"]
    assert abs(fest["Pulk-Fahrplan"]["mittel"] - std["Pulk-Fahrplan"]["mittel"]) < 0.10 * std["Pulk-Fahrplan"]["mittel"]
