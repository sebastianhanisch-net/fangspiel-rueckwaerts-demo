"""Presets: vollständig, gültige Werte, das erste gleich dem Standardwert; Schlüssel stimmen mit den Einstellungen überein."""

import frw_constants as C
import frw_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_allowed_and_names_match():
    for name, preset in C.PRESETS.items():
        assert preset["netz"] in C.NETZ_NAMEN and C.NETZ_NAMEN[preset["netz"]] == name


def test_default_preset_equals_the_default_setting():
    assert C.PRESETS[next(iter(C.PRESETS))] == {"netz": C.DEFAULT_NETZ}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_every_network_with_a_picture_has_a_preset():
    assert {p["netz"] for p in C.PRESETS.values()} == set(C.NETZ_NAMEN)


def test_help_texts_name_the_right_sizes():
    import frw_evaluation as ev

    for name, preset in C.PRESETS.items():
        netz = ev.netz_fuer(preset["netz"])
        if preset["netz"] != C.NETZ_HAUS_QUER:
            assert f"{netz[0]} Stationen, {len(netz[1])} Strecken" in C.PRESET_HELP[name], name
