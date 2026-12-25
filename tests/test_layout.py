"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, gewähltes Netz hervorgehoben.

Gewählt wird das Netz nur über den Schnellstart; die Regler unter den Bildern sind Ansichtsregler und heben die Hervorhebung nicht auf."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import frw_constants as C
import frw_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _hervorgehoben(at) -> list:
    return [name for name, typ in _typen(at).items() if typ == "primary"]


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_keine_regler_in_der_seitenleiste_die_das_netz_an_den_presets_vorbei_aendern():
    at = _app()
    assert not [w for art in REGLER_ARTEN for w in getattr(at.sidebar, art)]
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value == "🔙 Vom Fang aus rückwärts"


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    assert _hervorgehoben(_app()) == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _hervorgehoben(at) == [name]
    at.run()
    assert _hervorgehoben(at) == [name]


def test_ansichtsregler_heben_die_hervorhebung_nicht_auf():
    at = _app()
    at.slider(key="abbau_dreieck").set_value(3).run()
    at.slider(key="schritt_dreieck").set_value(1).run()
    at.selectbox(key="station_dreieck").set_value(7).run()
    assert _hervorgehoben(at) == [next(iter(C.PRESETS))]


def test_preset_klick_setzt_die_ansichtsregler_zurueck():
    at = _app()
    at.slider(key="schritt_dreieck").set_value(1).run()
    at.sidebar.button(key="preset_Dreiecksgitter").click().run()
    assert at.slider(key="schritt_dreieck").value == 5
