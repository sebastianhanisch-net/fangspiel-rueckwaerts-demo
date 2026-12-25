"""Erzeugt die eingefrorenen Zählungen der Demo (tools/frw_messung_ergebnis.json). Laufzeit rund eine Minute.

Aufruf im Demo-Ordner:  python tools/frw_messung.py

Alle zusammenhängenden Netze bis 8 Stationen (bis auf Umnummerierung) werden erzeugt: jedes Netz mit n Stationen entsteht aus einem mit n-1 Stationen durch eine neue
Station, Doppelte fallen über eine kanonische Kennung weg. Auf jedem laufen Rückwärtsrechnung und Abbauprobe (auch in der Gegenreihenfolge)."""

import json
import sys
from itertools import combinations, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from frw_abbau import abbau  # noqa: E402
from frw_loeser import loese  # noqa: E402
from frw_netz import bits, nachbarmasken, netz_aus, stadt  # noqa: E402
from frw_rng import SplitMix64  # noqa: E402

N_MAX = 8
DIAGONALEN_ZAHLEN = (0, 2, 4, 6)
DIAGONALEN_SEEDS = 200
STICHPROBE_8 = 120          # so viele Netze mit 8 Stationen werden mit ihren Ergebnissen festgehalten
ERGEBNIS = Path(__file__).resolve().parent / "frw_messung_ergebnis.json"


def kanon(nb):
    """Kanonische Kennung: Stationen nach (Grad, Grade der Nachbarn) gruppiert, innerhalb der Gruppen alle Folgen."""
    n = len(nb)
    grad = [bin(m).count("1") for m in nb]
    inv = [(grad[v], tuple(sorted(grad[u] for u in range(n) if nb[v] >> u & 1))) for v in range(n)]
    gruppen = {}
    for v in range(n):
        gruppen.setdefault(inv[v], []).append(v)
    teile = [gruppen[k] for k in sorted(gruppen)]
    nachb = [[u for u in range(n) if nb[v] >> u & 1 and u != v] for v in range(n)]
    best = None
    for wahl in product(*(permutations(t) for t in teile)):
        ordnung = [v for t in wahl for v in t]
        pos = [0] * n
        for i, v in enumerate(ordnung):
            pos[v] = i
        code = 0
        for v in ordnung:
            zeile = 0
            for u in nachb[v]:
                zeile |= 1 << pos[u]
            code = code << n | zeile
        if best is None or code < best:
            best = code
    return (tuple(sorted(inv)), best)


def alle_netze(n_max):
    """{n: Liste abgeschlossener Nachbarschaftsmasken} aller zusammenhängenden Netze bis n_max Stationen."""
    stufen = {1: [[1]]}
    for n in range(2, n_max + 1):
        neu = {}
        for nb in stufen[n - 1]:
            for m in range(1, 1 << (n - 1)):
                g = [x | (1 << (n - 1)) if m >> v & 1 else x for v, x in enumerate(nb)] + [m | 1 << (n - 1)]
                neu.setdefault(kanon(g), g)
        stufen[n] = list(neu.values())
    return stufen


def netz_aus_masken(nb):
    n = len(nb)
    return netz_aus(n, [(u, v) for u in range(n) for v in bits(nb[u]) if u < v])


def chordal(netz):
    """Kann man nacheinander immer eine Station entfernen, deren Nachbarn alle miteinander verbunden sind?"""
    n = netz[0]
    nb = nachbarmasken(netz)
    da = (1 << n) - 1
    for _ in range(n):
        for v in bits(da):
            m = nb[v] & da
            if all(m & ~nb[u] == 0 for u in bits(m)):
                da &= ~(1 << v)
                break
        else:
            return False
    return True


def bewerten(netz):
    """(ein Jäger reicht, chordal, Fangzeit beim besten Start oder None, Abweichungen Rechnung/Abbau, Abweichungen der Reihenfolgen)."""
    bester = loese(netz).bester_start()
    a, b = abbau(netz), abbau(netz, absteigend=True)
    return (bester is not None, chordal(netz), None if bester is None else bester[1],
            int((bester is not None) != a.zerlegbar), int(a.zerlegbar != b.zerlegbar))


def zaehle(netze):
    zeile = {"netze": len(netze), "ein": 0, "chordal_ein": 0, "chordal": 0, "tmax": 0, "abweichung": 0, "reihenfolge": 0}
    for nb in netze:
        ein, chord, t, ab, rf = bewerten(netz_aus_masken(nb))
        zeile["ein"] += ein
        zeile["chordal"] += chord
        zeile["chordal_ein"] += chord and ein
        zeile["abweichung"] += ab
        zeile["reihenfolge"] += rf
        if ein:
            zeile["tmax"] = max(zeile["tmax"], t)
    return zeile


def strecke_mehr(netze):
    """Netze mit n Stationen: (Paare aus Netz und fehlender Strecke, danach reicht ein Jäger, danach reicht er nicht mehr)."""
    paare = nicht_zu_ja = ja_zu_nicht = 0
    for nb in netze:
        netz = netz_aus_masken(nb)
        vorher = abbau(netz).zerlegbar
        for u, v in combinations(range(netz[0]), 2):
            if nb[u] >> v & 1:
                continue
            nachher = abbau((netz[0], sorted(netz[1] + [(u, v, 0)]))).zerlegbar
            paare += 1
            nicht_zu_ja += (not vorher) and nachher
            ja_zu_nicht += vorher and not nachher
    return [paare, nicht_zu_ja, ja_zu_nicht]


def mit_diagonalen(seed, anzahl):
    """Stadtplan (3 × 4) mit `anzahl` zusätzlichen Querstrecken in gemischt ausgewählten Feldern, je Feld höchstens eine."""
    n, strecken = stadt(3, 4, seed)
    felder = [(i, j) for i in range(2) for j in range(3)]
    zufall = SplitMix64(1000 + seed)
    for i in range(len(felder) - 1, 0, -1):
        j = zufall.below(i + 1)
        felder[i], felder[j] = felder[j], felder[i]
    strecken = list(strecken)
    for i, j in felder[:anzahl]:
        a = i * 4 + j
        strecken.append((a, a + 5, 0) if zufall.below(2) == 0 else (a + 1, a + 4, 0))
    return n, sorted(strecken)


def diagonalen(anzahl, seeds=DIAGONALEN_SEEDS):
    return sum(abbau(mit_diagonalen(s, anzahl)).zerlegbar for s in range(1, seeds + 1))


def rechne():
    netze = alle_netze(N_MAX)
    schritt = len(netze[8]) // STICHPROBE_8
    stichprobe = []
    for nb in netze[8][::schritt][:STICHPROBE_8]:
        netz = netz_aus_masken(nb)
        ein, chord, t, _, _ = bewerten(netz)
        stichprobe.append({"strecken": [[u, v] for u, v, _ in netz[1]], "ein": ein, "chordal": chord, "fangzeit": t})
    return {
        "zaehlung": {str(n): zaehle(netze[n]) for n in range(1, N_MAX + 1)},
        "strecke_mehr_7": strecke_mehr(netze[7]),
        "diagonalen": {str(k): diagonalen(k) for k in DIAGONALEN_ZAHLEN},
        "stichprobe_8": stichprobe,
    }


if __name__ == "__main__":
    daten = rechne()
    ERGEBNIS.write_text(json.dumps(daten, indent=1) + "\n", encoding="utf-8")
    for n, z in daten["zaehlung"].items():
        print(n, z)
    print("Strecke mehr (n=7):", daten["strecke_mehr_7"])
    print("Diagonalen:", daten["diagonalen"])
    print("Netze gesamt:", sum(z["netze"] for z in daten["zaehlung"].values()))
