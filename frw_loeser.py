"""Rückwärtsrechnung vom Fang aus für EINEN Jäger.

Eine Stellung ist (c, r): Station des Jägers, Station des Flüchtigen, der Jäger ist am Zug. Schritt 0 sind die Stellungen mit c = r (gefangen). Schritt t macht jede
Stellung fertig, in der der Jäger einen Zug nach c' hat, der sofort fängt (c' = r) oder nach dem jede Station, die der Flüchtige von r aus wählen kann, zu einer
schon fertigen Stellung (c', r') führt. Der Schritt, in dem eine Stellung fertig wird, ist die Zahl der Runden bis zum Fang bei bestem Spiel. Bringt ein Schritt nichts
Neues, endet die Rechnung; was offen ist, kann der Jäger nicht erzwingen.

Alles sind ganze Zahlen und Bitmasken, keine Reihenfolgen aus set oder dict. Gleichstand bei mehreren besten Starts: die kleinste Stationsnummer."""

from dataclasses import dataclass

from frw_netz import bits, nachbarmasken


@dataclass(frozen=True)
class Loesung:
    n: int
    rang: tuple            # rang[c][r] = Rückwärtsschritt, in dem die Stellung fertig wird; None = bleibt offen
    neu: tuple             # neu gewordene Stellungen je Schritt 0 bis zum letzten Schritt mit Neuem

    @property
    def stellungen(self) -> int:
        return self.n * self.n

    @property
    def offen(self) -> int:
        return self.stellungen - sum(self.neu)

    @property
    def letzter_neuer(self) -> int:
        return len(self.neu) - 1

    @property
    def letzter_schritt(self) -> int:
        """Bleiben Stellungen offen, gehört der Schritt dazu, der nichts Neues mehr bringt."""
        return self.letzter_neuer + (1 if self.offen else 0)

    def neu_in(self, t: int) -> int:
        return self.neu[t] if t <= self.letzter_neuer else 0

    def fertig_bis(self, t: int) -> int:
        return sum(self.neu[: t + 1])

    def fang_ab(self, c: int) -> int | None:
        """Runden bis zum Fang, wenn der Jäger auf c beginnt und der Flüchtige danach seine Station wählt; None: nicht zu erzwingen."""
        return None if any(x is None for x in self.rang[c]) else max(self.rang[c])

    def bester_start(self) -> tuple[int, int] | None:
        """(Station, Runden) mit den wenigsten Runden; bei Gleichstand die kleinste Station. None: kein Start erzwingt den Fang."""
        starts = [(t, c) for c in range(self.n) if (t := self.fang_ab(c)) is not None]
        if not starts:
            return None
        t, c = min(starts)
        return c, t

    def offene(self, c: int, t: int) -> int:
        """Zahl der Fluchtstationen, die vom Jäger auf c aus nach Schritt t noch offen sind."""
        return sum(1 for x in self.rang[c] if x is None or x > t)


def loese(netz) -> Loesung:
    n = netz[0]
    nb = nachbarmasken(netz)
    fertig = [1 << c for c in range(n)]                      # je Jägerstation: Menge der fertigen Fluchtstationen
    rang = [[0 if r == c else None for r in range(n)] for c in range(n)]
    neu = [n]
    t = 0
    while True:
        t += 1
        # gefangen[c]: Fluchtstationen, von denen der Flüchtige (am Zug) dem Jäger auf c nicht entkommt
        gefangen = []
        for c in range(n):
            maske = 1 << c
            for r in range(n):
                if nb[r] & ~fertig[c] == 0:
                    maske |= 1 << r
            gefangen.append(maske)
        naechste = []
        for c in range(n):
            maske = 1 << c
            for c2 in bits(nb[c]):
                maske |= gefangen[c2]
            naechste.append(maske)
        frisch = [naechste[c] & ~fertig[c] for c in range(n)]
        anzahl = sum(bin(m).count("1") for m in frisch)
        if anzahl == 0:
            break
        for c in range(n):
            for r in bits(frisch[c]):
                rang[c][r] = t
        fertig = naechste
        neu.append(anzahl)
    return Loesung(n, tuple(tuple(z) for z in rang), tuple(neu))
