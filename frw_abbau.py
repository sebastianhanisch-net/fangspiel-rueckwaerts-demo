"""Das Netz Station für Station abbauen („zerlegbar“). Kommt ohne Spiel aus.

Eine Station v darf weg, wenn es eine Nachbarstation u gibt, die mit allen übrigen Nachbarn von v verbunden ist (N[v] ist im Restnetz in N[u] enthalten).
Entfernt wird immer die kleinste entfernbare Station, deckend die Nachbarstation mit der kleinsten Nummer. Zerlegbar ist das Netz, wenn eine Station übrig bleibt."""

from dataclasses import dataclass

from frw_netz import bits, nachbarmasken


@dataclass(frozen=True)
class Abbau:
    schritte: tuple      # ((entfernte Station, deckende Station), ...) in der Reihenfolge des Entfernens
    rest: tuple          # Stationen, die am Ende übrig sind, aufsteigend

    @property
    def zerlegbar(self) -> bool:
        return len(self.rest) == 1

    def entfernt_bis(self, k: int) -> tuple:
        return tuple(v for v, _ in self.schritte[:k])


def decker(nb, v, da):
    """Kleinste Nachbarstation von v (in der Menge `da`), deren abgeschlossene Nachbarschaft die von v im Restnetz enthält; sonst None."""
    for u in bits(nb[v] & da):
        if u != v and (nb[v] & da) & ~nb[u] == 0:
            return u
    return None


def abbau(netz, absteigend: bool = False) -> Abbau:
    n = netz[0]
    nb = nachbarmasken(netz)
    da = (1 << n) - 1
    reihe = range(n - 1, -1, -1) if absteigend else range(n)
    schritte = []
    while bin(da).count("1") > 1:
        for v in reihe:
            if da >> v & 1:
                u = decker(nb, v, da)
                if u is not None:
                    schritte.append((v, u))
                    da &= ~(1 << v)
                    break
        else:
            break
    return Abbau(tuple(schritte), tuple(bits(da)))


def andere_nachbarn(netz, ergebnis: Abbau, k: int) -> tuple:
    """Für den k-ten Schritt (ab 1): übrige Nachbarn der entfernten Station außer der deckenden, vor dem Entfernen."""
    n = netz[0]
    nb = nachbarmasken(netz)
    da = (1 << n) - 1
    for v in ergebnis.entfernt_bis(k - 1):
        da &= ~(1 << v)
    v, u = ergebnis.schritte[k - 1]
    return tuple(w for w in bits(nb[v] & da) if w not in (v, u))


def reststrecken(netz, entfernt) -> list:
    """Strecken, deren beide Enden noch da sind."""
    weg = set(entfernt)
    return [(u, v) for u, v, _ in netz[1] if u not in weg and v not in weg]
