"""Randfälle: eine und zwei Stationen, getrenntes Netz, Dreieck gegen Viereck, Regler-Grenzen."""

import pytest

import frw_constants as C
import frw_evaluation as ev
from frw_abbau import abbau
from frw_loeser import loese
from frw_netz import netz_aus, pfad, ring


def test_one_station_is_caught_at_once():
    netz = (1, [])
    l = loese(netz)
    assert l.neu == (1,) and l.offen == 0 and l.letzter_schritt == 0 and l.bester_start() == (0, 0)
    a = abbau(netz)
    assert a.schritte == () and a.rest == (0,) and a.zerlegbar


def test_two_stations():
    netz = pfad(2)
    l = loese(netz)
    assert l.neu == (2, 2) and l.bester_start() == (0, 1) and l.letzter_schritt == 1
    assert abbau(netz).schritte == ((0, 1),) and abbau(netz).rest == (1,)


def test_two_stations_without_a_street():
    netz = netz_aus(2, [])
    l = loese(netz)
    assert l.offen == 2 and l.bester_start() is None and l.letzter_schritt == 1
    assert abbau(netz).rest == (0, 1) and not abbau(netz).zerlegbar


def test_triangle_yes_square_no():
    assert loese(ring(3)).bester_start() == (0, 1) and abbau(ring(3)).zerlegbar
    viereck = ring(4)
    assert loese(viereck).bester_start() is None and abbau(viereck).rest == (0, 1, 2, 3)


def test_unknown_network_raises():
    with pytest.raises(ValueError):
        ev.netz_fuer("unsinn")
    with pytest.raises(ValueError):
        ev.positionen("ring")


def test_every_network_of_the_demo_has_regulators_within_bounds():
    for schluessel in C.NETZ_NAMEN:
        w = ev.netzwerte(schluessel)
        grenzen = ev.regler_grenzen(w)
        assert set(grenzen) == {"abbau", "schritt", "station"}
        for lo, hi, vorgabe in grenzen.values():
            assert lo <= vorgabe <= hi
        assert grenzen["schritt"][1] >= 1 and grenzen["abbau"][1] >= 1        # sonst bräche st.slider
        assert len(ev.positionen(schluessel)) == w.stationen <= 12
