"""Orakel 2: die Ränge der Rückwärtsrechnung gegen eine rekursive Vorwärtssuche mit Rundenzähler (Python-Mengen, keine Bitmasken).

Frage je Stellung: Kann der Jäger am Zug den Fang in höchstens t Runden erzwingen? Der Rang ist das kleinste t; gibt es bis n*n keines, ist er None."""

from functools import lru_cache

from frw_loeser import loese
from frw_netz import netz_aus
from frw_rng import SplitMix64


def raenge_vorwaerts(netz):
    n = netz[0]
    nb = [{v} for v in range(n)]
    for u, v, _ in netz[1]:
        nb[u].add(v)
        nb[v].add(u)

    @lru_cache(maxsize=None)
    def kann(c, r, t):
        if c == r:
            return True
        if t == 0:
            return False
        for c2 in sorted(nb[c]):
            if c2 == r:
                return True
            if all(kann(c2, r2, t - 1) for r2 in sorted(nb[r]) if r2 != c2):
                return True
        return False

    return tuple(tuple(next((t for t in range(n * n + 1) if kann(c, r, t)), None) for r in range(n)) for c in range(n))


def zufallsnetz(zufall, n):
    """Zusammenhängendes Netz: erst ein zufälliger Baum, dann jede weitere Strecke mit zufälliger Wahrscheinlichkeit."""
    paare = [(zufall.below(v), v) for v in range(1, n)]
    dichte = zufall.below(70)
    for u in range(n):
        for v in range(u + 1, n):
            if (u, v) not in paare and zufall.below(100) < dichte:
                paare.append((u, v))
    return netz_aus(n, paare)


def test_random_networks_up_to_seven_stations():
    zufall = SplitMix64(2024)
    gewinnbar = 0
    for i in range(200):
        netz = zufallsnetz(zufall, 2 + i % 6)
        soll = raenge_vorwaerts(netz)
        l = loese(netz)
        assert l.rang == soll, netz
        starts = [(max(z), c) for c, z in enumerate(soll) if None not in z]
        erwartet = None if not starts else (min(starts)[1], min(starts)[0])
        assert l.bester_start() == erwartet
        gewinnbar += erwartet is not None
    assert 20 < gewinnbar < 180                          # beide Fälle kommen oft genug vor


def test_renumbering_changes_nothing_but_the_numbers():
    zufall = SplitMix64(7)
    for i in range(50):
        netz = zufallsnetz(zufall, 3 + i % 5)
        n = netz[0]
        neu = list(range(n))
        for k in range(n - 1, 0, -1):
            j = zufall.below(k + 1)
            neu[k], neu[j] = neu[j], neu[k]
        anders = netz_aus(n, [(neu[u], neu[v]) for u, v, _ in netz[1]])
        a, b = loese(netz), loese(anders)
        assert a.neu == b.neu
        assert all(a.rang[c][r] == b.rang[neu[c]][neu[r]] for c in range(n) for r in range(n))
