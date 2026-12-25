"""Handrechnung an den zwei Häusern, Netzhilfen und Gleichstandsregeln."""

from frw_abbau import abbau, andere_nachbarn, reststrecken
from frw_loeser import loese
from frw_netz import bits, dreiecksgitter, gitter, gitter_positionen, haus, nachbarmasken, pfad, rad, ring, stadt


def nachbarn(netz):
    return [list(bits(m)) for m in nachbarmasken(netz)]


def stellungen_mit_rang(l, t):
    return [(c, r) for c in range(l.n) for r in range(l.n) if l.rang[c][r] == t]


def offene_stellungen(l):
    return [(c, r) for c in range(l.n) for r in range(l.n) if l.rang[c][r] is None]


def test_neighbourhoods_of_the_two_houses(haus_ohne, haus_mit):
    assert nachbarn(haus_mit) == [[0, 1, 3], [0, 1, 2, 3], [1, 2, 3, 4], [0, 1, 2, 3, 4], [2, 3, 4]]
    assert nachbarn(haus_ohne) == [[0, 1, 3], [0, 1, 2], [1, 2, 3, 4], [0, 2, 3, 4], [2, 3, 4]]


def test_house_with_brace_by_hand(haus_mit):
    l = loese(haus_mit)
    assert l.neu == (5, 14, 6) and l.offen == 0 and l.letzter_schritt == 2
    assert l.bester_start() == (3, 1)
    assert [l.fang_ab(c) for c in range(5)] == [2, 2, 2, 1, 2]
    a = abbau(haus_mit)
    assert a.schritte == ((0, 1), (1, 2), (2, 3), (3, 4)) and a.rest == (4,) and a.zerlegbar


def test_house_without_brace_by_hand(haus_ohne):
    l = loese(haus_ohne)
    assert l.neu == (5, 12, 2) and l.offen == 6 and l.letzter_neuer == 2 and l.letzter_schritt == 3
    assert offene_stellungen(l) == [(0, 2), (1, 3), (2, 0), (3, 1), (4, 0), (4, 1)]
    assert stellungen_mit_rang(l, 2) == [(0, 4), (1, 4)]
    assert l.bester_start() is None and all(l.fang_ab(c) is None for c in range(5))
    a = abbau(haus_ohne)
    assert a.schritte == ((4, 2),) and a.rest == (0, 1, 2, 3) and not a.zerlegbar


def test_step_zero_is_exactly_the_diagonal(haus_ohne):
    l = loese(haus_ohne)
    assert stellungen_mit_rang(l, 0) == [(c, c) for c in range(5)]


def test_counting_per_step_is_consistent(haus_ohne, haus_mit):
    for netz in (haus_ohne, haus_mit, dreiecksgitter(3, 4), pfad(12)):
        l = loese(netz)
        assert [len(stellungen_mit_rang(l, t)) for t in range(len(l.neu))] == list(l.neu)
        assert all(x > 0 for x in l.neu)                                  # keine Lücke: jeder Schritt davor bringt Neues
        assert l.fertig_bis(l.letzter_neuer) + l.offen == l.stellungen
        assert l.neu_in(l.letzter_neuer + 1) == 0


def test_best_start_takes_the_smallest_station_on_ties():
    l = loese(pfad(4))
    assert [l.fang_ab(c) for c in range(4)] == [3, 2, 2, 3] and l.bester_start() == (1, 2)


def test_dismantling_takes_the_smallest_station_and_the_smallest_cover():
    # vollständiges Netz aus 4 Stationen: immer die kleinste Station, gedeckt von der kleinsten anderen
    netz = (4, [(u, v, 0) for u in range(4) for v in range(u + 1, 4)])
    assert abbau(netz).schritte == ((0, 1), (1, 2), (2, 3))
    assert abbau(netz, absteigend=True).schritte == ((3, 0), (2, 0), (1, 0))
    assert abbau(netz, absteigend=True).rest == (0,)


def test_other_neighbours_and_remaining_streets(haus_mit):
    a = abbau(haus_mit)
    assert andere_nachbarn(haus_mit, a, 1) == (3,)                        # Station 0: Nachbarn 1 (deckt) und 3
    assert andere_nachbarn(haus_mit, a, 2) == (3,)                        # Station 1 ohne die 0: Nachbarn 2 (deckt) und 3
    assert andere_nachbarn(haus_mit, a, 4) == ()
    assert reststrecken(haus_mit, a.entfernt_bis(2)) == [(2, 3), (2, 4), (3, 4)]


def test_the_network_helpers():
    assert len(gitter(3, 4)[1]) == 17 and len(dreiecksgitter(3, 4)[1]) == 23 and len(dreiecksgitter(3, 4)[1]) == 17 + 6
    assert len(stadt(3, 4, 37)[1]) == 13
    assert len(haus(False)[1]) == 6 and len(haus(True)[1]) == 7
    assert len(ring(8)[1]) == 8 and len(rad(8)[1]) == 16 and rad(8)[0] == 9
    assert gitter_positionen(3, 4)[5] == (1, -1)
    assert all(u < v for u, v, _ in dreiecksgitter(3, 4)[1])
