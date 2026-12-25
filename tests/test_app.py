"""AppTest: Standard, jeder Schnellstart-Knopf, jeder Regler an beiden Grenzen, Permalink und der PDF-Knopf."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import frw_constants as C
import frw_evaluation as ev

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def _klick(at, key):
    at.button(key=key).click().run()
    assert not at.exception, [str(e) for e in at.exception]


def _preset(at, netz):
    name = next(n for n, p in C.PRESETS.items() if p["netz"] == netz)
    _klick(at, f"preset_{name}")


def test_app_loads_with_the_triangle_grid_at_the_end_of_both_computations():
    at = _fresh_app()
    assert at.session_state["netz_wahl"] == C.NETZ_DREIECK
    assert _metrics(at) == {"Entfernte Stationen": "11", "Übrige Stationen": "1", "Stellungen fertig": "144 von 144", "Neu in diesem Schritt": "18"}
    assert at.session_state["abbau_dreieck"] == 11 and at.session_state["schritt_dreieck"] == 5 and at.session_state["station_dreieck"] == 1
    assert any("Ja, hier reicht ein Jäger" in s.value for s in at.success)


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert len(labels) == len(C.PRESETS) + 1
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


@pytest.mark.parametrize("netz", list(C.NETZ_NAMEN))
def test_every_preset_shows_its_network(netz):
    at = _fresh_app()
    _preset(at, netz)
    assert at.session_state["netz_wahl"] == netz
    w = ev.netzwerte(netz)
    assert _metrics(at)["Stellungen fertig"] == f"{w.loesung.fertig_bis(w.loesung.letzter_schritt)} von {w.loesung.stellungen}"
    art, text = ev.verdict_kern(w)
    assert any(text == x.value for x in getattr(at, art))


@pytest.mark.parametrize("netz", list(C.NETZ_NAMEN))
@pytest.mark.parametrize("rand", [0, 1])
def test_both_sliders_and_the_station_at_both_ends(netz, rand):
    at = _fresh_app()
    _preset(at, netz)
    grenzen = ev.regler_grenzen(ev.netzwerte(netz))
    at.slider(key=f"abbau_{netz}").set_value(grenzen["abbau"][rand]).run()
    at.slider(key=f"schritt_{netz}").set_value(grenzen["schritt"][rand]).run()
    at.selectbox(key=f"station_{netz}").set_value(grenzen["station"][rand]).run()
    assert not at.exception, [str(e) for e in at.exception]
    w = ev.netzwerte(netz)
    assert _metrics(at)["Entfernte Stationen"] == str(grenzen["abbau"][rand])
    assert _metrics(at)["Stellungen fertig"] == f"{w.loesung.fertig_bis(grenzen['schritt'][rand])} von {w.loesung.stellungen}"


def test_step_zero_shows_only_the_diagonal():
    at = _fresh_app()
    at.slider(key="schritt_dreieck").set_value(0).run()
    assert _metrics(at)["Stellungen fertig"] == "12 von 144" and _metrics(at)["Neu in diesem Schritt"] == "12"
    assert any("Noch nicht entschieden" in i.value for i in at.info)


def test_no_verdict_only_at_the_step_without_news():
    at = _fresh_app()
    _preset(at, C.NETZ_HAUS)
    assert any("Ein Jäger reicht nicht" in x.value for x in at.warning)
    at.slider(key="schritt_haus").set_value(2).run()
    assert not any("Ein Jäger reicht nicht" in x.value for x in at.warning if "Schritt" in x.value)
    assert _metrics(at)["Neu in diesem Schritt"] == "2"


def test_permalink_is_read_and_clamped():
    at = _fresh_app(netz="plan", schritt="3", station="4", abbau="2")
    assert at.session_state["netz_wahl"] == "plan"
    assert (at.session_state["schritt_plan"], at.session_state["station_plan"], at.session_state["abbau_plan"]) == (3, 4, 2)
    at = _fresh_app(netz="haus", schritt="99", station="-5", abbau="abc")
    assert (at.session_state["schritt_haus"], at.session_state["station_haus"], at.session_state["abbau_haus"]) == (3, 0, 1)
    at = _fresh_app(netz="unsinn")
    assert at.session_state["netz_wahl"] == C.DEFAULT_NETZ


def test_the_address_line_follows_the_state():
    at = _fresh_app()
    at.slider(key="schritt_dreieck").set_value(2).run()
    qp = {k: v if isinstance(v, str) else v[0] for k, v in at.query_params.items()}      # je nach Streamlit-Version Text oder Liste
    assert qp == {"netz": "dreieck", "schritt": "2", "station": "1", "abbau": "11"}


def test_switching_networks_and_back_starts_at_the_defaults_again():
    at = _fresh_app()
    at.slider(key="abbau_dreieck").set_value(2).run()
    _preset(at, C.NETZ_HAUS)
    _preset(at, C.NETZ_DREIECK)
    assert at.slider(key="abbau_dreieck").value == 11


def test_pdf_is_built_only_on_click_and_dropped_when_the_state_changes():
    at = _fresh_app()
    assert not at.get("download_button")
    _klick(at, "pdf_knopf")
    assert at.get("download_button")
    assert at.session_state["pdf"][0][:5] == b"%PDF-"
    at.slider(key="schritt_dreieck").set_value(1).run()
    assert not at.get("download_button")


@pytest.mark.parametrize("netz", list(C.NETZ_NAMEN))
def test_pdf_for_every_network(netz):
    at = _fresh_app()
    _preset(at, netz)
    _klick(at, "pdf_knopf")
    assert at.session_state["pdf"][0][:5] == b"%PDF-"


def test_the_tables_of_networks_and_counts_are_shown():
    at = _fresh_app()
    assert len(at.table) == 2
    assert list(at.table[0].value["Netz"]) == list(C.TABELLEN_NAMEN.values())
    assert list(at.table[1].value["Netze"])[-1] == "11117"
