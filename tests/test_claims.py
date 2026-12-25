"""Jede Zahl aus README und App, neu gerechnet. Die teure Zählung bis 8 Stationen liegt eingefroren in tools/frw_messung_ergebnis.json (tools/frw_messung.py
erzeugt sie); bis 7 Stationen wird sie hier vollständig neu gerechnet, bei 8 eine Stichprobe."""

import json
from pathlib import Path

import networkx as nx

import frw_constants as C
import frw_evaluation as ev
import frw_messung as M
from frw_abbau import abbau, reststrecken
from frw_loeser import loese
from frw_netz import netz_aus

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
DATEN = json.loads(M.ERGEBNIS.read_text(encoding="utf-8"))

# Netze der App (README, Tabelle „Sieben Netze“): Stationen, Strecken, neue Stellungen je Schritt ab 0, offene Stellungen, bester Start, Abbauschritte, Rest
NETZE = {
    C.NETZ_DREIECK: (12, 23, (12, 46, 12, 22, 34, 18), 0, (1, 3), 11, 1),
    C.NETZ_PLAN: (12, 13, (12, 26, 5, 8, 3, 8, 8, 6, 2), 66, None, 6, 6),
    C.NETZ_HAUS: (5, 6, (5, 12, 2), 6, None, 1, 4),
    C.NETZ_HAUS_QUER: (5, 7, (5, 14, 6), 0, (3, 1), 4, 1),
    C.NETZ_GITTER: (12, 17, (12, 34), 98, None, 0, 12),
    C.NETZ_RAD: (9, 16, (9, 32, 40), 0, (8, 1), 8, 1),
    C.NETZ_RING: (8, 8, (8, 16), 40, None, 0, 8),
}


def test_the_seven_networks_of_the_tables():
    for schluessel, (n, m, neu, offen, start, schritte, rest) in NETZE.items():
        w = ev.netzwerte(schluessel)
        assert (w.stationen, w.strecken) == (n, m), schluessel
        assert w.loesung.neu == neu and w.loesung.offen == offen and w.loesung.bester_start() == start, schluessel
        assert len(w.abbau.schritte) == schritte and len(w.abbau.rest) == rest, schluessel
    for zahlen in ("12, 46, 12, 22, 34, 18", "12, 26, 5, 8, 3, 8, 8, 6, 2"):
        assert zahlen in README


def test_triangle_grid_catch_time_per_start_and_more_steps_than_rounds():
    l = loese(ev.netz_fuer(C.NETZ_DREIECK))
    assert [l.fang_ab(c) for c in range(12)] == [4, 3, 4, 5, 4, 3, 3, 4, 5, 4, 3, 4]
    assert l.bester_start() == (1, 3) and l.letzter_neuer == 5
    assert "4, 3, 4, 5, 4, 3, 3, 4, 5, 4, 3, 4" in README and "5 Schritte" in README


def test_on_the_example_plan_the_two_squares_remain():
    netz = ev.netz_fuer(C.NETZ_PLAN)
    a = abbau(netz)
    assert a.rest == (0, 1, 2, 4, 5, 6) == abbau(netz, absteigend=True).rest
    rest = sorted(reststrecken(netz, a.entfernt_bis(len(a.schritte))))
    assert rest == [(0, 1), (0, 4), (1, 2), (1, 5), (2, 6), (4, 5), (5, 6)]          # zwei Viererringe 0-1-5-4 und 1-2-6-5
    assert "0, 1, 2, 4, 5 und 6" in README


def test_the_counts_in_app_and_readme_match_the_frozen_run():
    daten = {int(n): (z["netze"], z["ein"], z["chordal_ein"], z["tmax"]) for n, z in DATEN["zaehlung"].items()}
    assert daten == C.ZAEHLUNG
    assert all(z["chordal"] == z["chordal_ein"] for z in DATEN["zaehlung"].values())      # jedes chordale Netz schafft ein Jäger
    assert all(z["abweichung"] == 0 and z["reihenfolge"] == 0 for z in DATEN["zaehlung"].values())
    assert sum(z["netze"] for z in DATEN["zaehlung"].values()) == C.NETZE_BIS_8 == 12113
    assert tuple(DATEN["strecke_mehr_7"]) == C.STRECKE_MEHR_7
    assert {int(k): v for k, v in DATEN["diagonalen"].items()} == C.DIAGONALEN
    assert "12113" in README
    for n, (netze, ein, chord, tmax) in C.ZAEHLUNG.items():
        if n >= 2:
            assert f"| {n} | {netze} | {ein} | {chord} | {tmax} |" in README


def netze_bis_7():
    netze = {n: [] for n in range(1, 8)}
    for g in nx.graph_atlas_g():
        if len(g) >= 1 and nx.is_connected(g):
            netze[len(g)].append(M.nachbarmasken(netz_aus(len(g), list(g.edges()))))
    return netze


def test_counts_up_to_seven_stations_recomputed_from_the_atlas():
    netze = netze_bis_7()
    for n in range(1, 8):
        z = M.zaehle(netze[n])
        assert (z["netze"], z["ein"], z["chordal_ein"], z["tmax"]) == C.ZAEHLUNG[n], n
        assert z["chordal"] == z["chordal_ein"] and z["abweichung"] == 0 and z["reihenfolge"] == 0
    assert tuple(M.strecke_mehr(netze[7])) == C.STRECKE_MEHR_7
    assert "8361" in README and "842" in README and "754" in README


def test_from_seven_stations_at_most_n_minus_4_rounds():
    assert all(C.ZAEHLUNG[n][3] == n - 4 for n in (7, 8))
    assert "n − 4" in README


def test_sample_of_the_eight_station_networks():
    stichprobe = DATEN["stichprobe_8"]
    assert len(stichprobe) == M.STICHPROBE_8
    kennungen = set()
    for eintrag in stichprobe:
        netz = netz_aus(8, [tuple(p) for p in eintrag["strecken"]])
        g = nx.Graph(eintrag["strecken"])
        assert len(g) == 8 and nx.is_connected(g)
        kennungen.add(M.kanon(M.nachbarmasken(netz)))
        ein, chord, t, ab, rf = M.bewerten(netz)
        assert (ein, chord, t, ab, rf) == (eintrag["ein"], eintrag["chordal"], eintrag["fangzeit"], 0, 0)
    assert len(kennungen) == M.STICHPROBE_8                                    # keine zwei gleichen Netze


def test_city_plans_with_extra_cross_streets():
    assert {k: M.diagonalen(k) for k in M.DIAGONALEN_ZAHLEN} == C.DIAGONALEN
    assert C.DIAGONALEN_SEEDS == M.DIAGONALEN_SEEDS == 200
    assert "2 Pläne" in README and "7, 16 und 46" in README


def test_no_city_plan_of_seed_1_to_40_is_won_by_one_hunter():
    from frw_netz import stadt

    assert not [s for s in range(1, 41) if loese(stadt(3, 4, s)).bester_start() is not None]
    assert "Seed 1 bis 40" in README


def test_one_hunter_positions_of_the_example_plan():
    assert loese(ev.netz_fuer(C.NETZ_PLAN)).stellungen == 144
    assert "144 Stellungen" in README
