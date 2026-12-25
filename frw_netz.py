"""Netze: die Stationen und Strecken der Demo. Nur Standardbibliothek und der eigene Zufallsgenerator.

Ein Netz ist (n, strecken) mit strecken = sortierte Liste von (u, v, art), u < v; die Stationen heißen 0 bis n-1, `art` ist die Nummer des Verkehrsmittels
(in dieser Demo spielt sie keine Rolle). Alle Ergebnisse sind Listen oder Tupel in fester Reihenfolge (nie Reihenfolgen aus set oder dict)."""

from frw_rng import SplitMix64


def netz_aus(n, paare, art=0):
    """Netz aus Stationenpaaren; die Paare werden geordnet und sortiert, alle mit derselben Art."""
    return n, sorted((min(u, v), max(u, v), art) for u, v in paare)


def pfad(n):
    return netz_aus(n, [(i, i + 1) for i in range(n - 1)])


def ring(n):
    return netz_aus(n, [(i, (i + 1) % n) for i in range(n)])


def rad(n):
    """Ring aus n Stationen (0 bis n-1) und eine Mitte (Station n), die mit allen verbunden ist."""
    return netz_aus(n + 1, [(i, (i + 1) % n) for i in range(n)] + [(i, n) for i in range(n)])


def gitter(zeilen, spalten):
    paare = []
    for z in range(zeilen):
        for s in range(spalten):
            v = z * spalten + s
            if s + 1 < spalten:
                paare.append((v, v + 1))
            if z + 1 < zeilen:
                paare.append((v, v + spalten))
    return netz_aus(zeilen * spalten, paare)


def dreiecksgitter(zeilen, spalten):
    """Gitter mit je einer Querstrecke in jedem Feld (von links oben nach rechts unten)."""
    n, strecken = gitter(zeilen, spalten)
    for z in range(zeilen - 1):
        for s in range(spalten - 1):
            v = z * spalten + s
            strecken.append((v, v + spalten + 1, 0))
    return n, sorted(strecken)


def haus(querstrebe: bool):
    """Quadrat 0-1-2-3 mit einem Dach (Station 4) an 2 und 3; die Querstrebe ist die Strecke 1-3."""
    paare = [(0, 1), (1, 2), (2, 3), (0, 3), (2, 4), (3, 4)]
    if querstrebe:
        paare.append((1, 3))
    return netz_aus(5, paare)


HAUS_POSITIONEN = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.5, 1.8)]


def stadt_teile(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Zufälliger Stadtplan auf dem Gitter, getrennt nach (n, Spannbaum, weitere Strecken).

    Die Gitterstrecken werden gemischt (Fisher-Yates); eine Strecke, die zwei noch getrennte Teile verbindet, gehört zum Spannbaum, jede andere kommt mit
    Wahrscheinlichkeit p_extra hinzu. Jede Strecke bekommt eine von `arten` Verkehrsmittel-Arten."""
    zufall = SplitMix64(seed)
    n, alle = gitter(zeilen, spalten)
    rest = list(alle)
    for i in range(len(rest) - 1, 0, -1):
        j = zufall.below(i + 1)
        rest[i], rest[j] = rest[j], rest[i]
    wurzel = list(range(n))

    def finde(x):
        while wurzel[x] != x:
            wurzel[x] = wurzel[wurzel[x]]
            x = wurzel[x]
        return x

    baum, weitere = [], []
    for u, v, _ in rest:
        a, b = finde(u), finde(v)
        if a != b:
            wurzel[a] = b
            baum.append((u, v, zufall.below(arten)))
        elif zufall.uniform() < p_extra:
            weitere.append((u, v, zufall.below(arten)))
    return n, sorted(baum), sorted(weitere)


def stadt(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Der ganze Stadtplan: Spannbaum und weitere Strecken zusammen."""
    n, baum, weitere = stadt_teile(zeilen, spalten, seed, p_extra, arten)
    return n, sorted(baum + weitere)


def gitter_positionen(zeilen, spalten):
    """Koordinaten fürs Bild, Zeile 0 oben. Nur zum Zeichnen: nichts rechnet damit."""
    return [(s, -z) for z in range(zeilen) for s in range(spalten)]


def nachbarmasken(netz, offen=False):
    """Bitmaske der Nachbarn je Station; abgeschlossen (mit der Station selbst: Stehenbleiben ist erlaubt), wenn offen=False."""
    n, strecken = netz
    masken = [0 if offen else 1 << v for v in range(n)]
    for u, v, _ in strecken:
        masken[u] |= 1 << v
        masken[v] |= 1 << u
    return masken


def bits(maske):
    """Die gesetzten Bits einer Maske, aufsteigend."""
    v = 0
    while maske:
        if maske & 1:
            yield v
        maske >>= 1
        v += 1
