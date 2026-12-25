"""Orakel 1: die Antwort „ein Jäger reicht“ gegen eine Abbauprobe mit anderem Rechenweg.

Die Probe hier probiert ALLE Abbaureihenfolgen durch (Python-Mengen, ohne Bitmasken) und läuft auf allen zusammenhängenden Netzen bis 7 Stationen aus dem Atlas von networkx.
Sie darf weder vom Rückwärtsrechnen noch von `frw_abbau` abweichen."""

from functools import lru_cache

import networkx as nx

from frw_abbau import abbau
from frw_loeser import loese
from frw_netz import netz_aus


def atlas_netze():
    for g in nx.graph_atlas_g():
        if len(g) >= 1 and nx.is_connected(g):
            yield netz_aus(len(g), list(g.edges()))


def zerlegbar_alle_reihenfolgen(netz) -> bool:
    n = netz[0]
    nb = [{v} for v in range(n)]
    for u, v, _ in netz[1]:
        nb[u].add(v)
        nb[v].add(u)

    @lru_cache(maxsize=None)
    def geht(rest):
        if len(rest) == 1:
            return True
        for v in rest:
            meine = nb[v] & rest
            if any(meine <= nb[u] for u in meine if u != v) and geht(rest - {v}):
                return True
        return False

    return geht(frozenset(range(n)))


def test_all_networks_up_to_seven_stations():
    anzahl = {}
    ja = 0
    for netz in atlas_netze():
        anzahl[netz[0]] = anzahl.get(netz[0], 0) + 1
        soll = zerlegbar_alle_reihenfolgen(netz)
        assert (loese(netz).bester_start() is not None) == soll, netz
        assert abbau(netz).zerlegbar == soll and abbau(netz, absteigend=True).zerlegbar == soll, netz
        ja += soll
    assert anzahl == {1: 1, 2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853}
    assert ja == 1 + 1 + 2 + 5 + 16 + 68 + 403
