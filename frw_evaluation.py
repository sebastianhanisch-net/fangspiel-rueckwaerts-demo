"""Die Netze der Demo, ihre Kennzahlen, die Texte und die Verdikte (reine Funktionen; die App ruft st.<Art>(Text))."""

from dataclasses import dataclass

import frw_constants as C
from frw_abbau import Abbau, abbau, andere_nachbarn
from frw_loeser import Loesung, loese
from frw_netz import (
    HAUS_POSITIONEN,
    dreiecksgitter,
    gitter,
    gitter_positionen,
    haus,
    rad,
    ring,
    stadt,
)


def netz_fuer(schluessel: str):
    if schluessel == C.NETZ_DREIECK:
        return dreiecksgitter(C.ZEILEN, C.SPALTEN)
    if schluessel == C.NETZ_PLAN:
        return stadt(C.ZEILEN, C.SPALTEN, C.PLAN_SEED)
    if schluessel == C.NETZ_HAUS:
        return haus(False)
    if schluessel == C.NETZ_HAUS_QUER:
        return haus(True)
    if schluessel == C.NETZ_GITTER:
        return gitter(C.ZEILEN, C.SPALTEN)
    if schluessel == C.NETZ_RAD:
        return rad(8)
    if schluessel == C.NETZ_RING:
        return ring(8)
    raise ValueError(f"Unbekanntes Netz: {schluessel!r}")


def positionen(schluessel: str):
    """Koordinaten der vier Netze, die ein Bild haben (die übrigen stehen nur in der Tabelle)."""
    if schluessel in (C.NETZ_DREIECK, C.NETZ_PLAN):
        return gitter_positionen(C.ZEILEN, C.SPALTEN)
    if schluessel in (C.NETZ_HAUS, C.NETZ_HAUS_QUER):
        return list(HAUS_POSITIONEN)
    raise ValueError(f"Kein Bild für das Netz: {schluessel!r}")


@dataclass(frozen=True)
class Netzwerte:
    schluessel: str
    netz: tuple
    loesung: Loesung
    abbau: Abbau

    @property
    def stationen(self) -> int:
        return self.netz[0]

    @property
    def strecken(self) -> int:
        return len(self.netz[1])


def netzwerte(schluessel: str) -> Netzwerte:
    netz = netz_fuer(schluessel)
    return Netzwerte(schluessel, netz, loese(netz), abbau(netz))


def regler_grenzen(w: Netzwerte) -> dict:
    """{Regler: (Minimum, Maximum, Vorgabe)}; der Abbauschritt und der Rückwärtsschritt beginnen am Ende, die Station am besten Start (sonst 0)."""
    anzahl = len(w.abbau.schritte)
    bester = w.loesung.bester_start()
    return {
        "abbau": (0, anzahl, anzahl),
        "schritt": (0, w.loesung.letzter_schritt, w.loesung.letzter_schritt),
        "station": (0, w.stationen - 1, bester[0] if bester else 0),
    }


def runden_text(t: int) -> str:
    return "1 Runde" if t == 1 else f"{t} Runden"


def stationen_text(stationen) -> str:
    return ", ".join(str(v) for v in stationen)


# --- Reiter „Rückwärts rechnen“ ----------------------------------------------------------------------------------------------------------------

def stations_schilder(l: Loesung, c: int, t: int) -> dict:
    """Je Station des Flüchtigen: Runden bis zum Fang vom Jäger auf c aus, soweit bis Schritt t bekannt; sonst „offen“."""
    schilder = {}
    for r in range(l.n):
        rang = l.rang[c][r]
        if rang is None or rang > t:
            schilder[r] = "offen"
        else:
            schilder[r] = runden_text(rang) + (" (neu)" if rang == t and t > 0 else "")
    return schilder


def station_text(l: Loesung, c: int, t: int) -> str:
    offen = l.offene(c, t)
    if offen:
        return f"Vom Jäger auf Station {c} aus sind nach Schritt {t} noch {offen} von {l.n} Stationen des Flüchtigen offen."
    return (f"Vom Jäger auf Station {c} aus ist jede Station des Flüchtigen fertig: Von hier fällt der Fang in höchstens "
            f"{runden_text(l.fang_ab(c))}, auch gegen den besten Flüchtigen.")


def verdict_rechnen(l: Loesung, t: int) -> tuple[str, str]:
    """Verdikt nach Rückwärtsschritt t. „Reicht nicht“ erst, wenn ein Schritt nichts Neues mehr bringt."""
    bester = l.bester_start()
    if bester is not None and bester[1] <= t:
        c, runden = bester
        text = (f"**Ein Jäger reicht.** Vom Jäger auf Station {c} aus ist jede Station des Flüchtigen fertig: Der Fang fällt von dort in höchstens "
                f"{runden_text(runden)}.")
        if l.fertig_bis(t) < l.stellungen:
            text += " Weitere Stellungen werden in späteren Schritten fertig."
        return "success", text
    if t > l.letzter_neuer:
        return "warning", (f"**Ein Jäger reicht nicht.** Schritt {t} bringt keine neue Stellung mehr, {l.offen} von {l.stellungen} Stellungen bleiben "
                           "offen, und von keiner Station des Jägers aus sind alle Stationen des Flüchtigen fertig.")
    return "info", (f"**Noch nicht entschieden.** Nach Schritt {t} fehlt an jeder Station des Jägers mindestens eine Station des Flüchtigen; "
                    f"{l.fertig_bis(t)} von {l.stellungen} Stellungen sind fertig.")


def schritte_hinweis(l: Loesung) -> str:
    """Hinweis, wenn die Rechnung mehr Schritte braucht als der beste Start Runden; sonst leer."""
    bester = l.bester_start()
    if bester is None or l.letzter_neuer <= bester[1]:
        return ""
    return (f"Die Rechnung braucht {l.letzter_neuer} Schritte, der beste Start nur {runden_text(bester[1])}: Auch die Stellungen, in denen der Jäger "
            "ungünstig steht, werden mitgerechnet.")


# --- Reiter „Netz abbauen“ ---------------------------------------------------------------------------------------------------------------------

def abbau_text(w: Netzwerte, k: int) -> str:
    """Was im k-ten Abbauschritt geschieht."""
    if k == 0:
        return "Noch ist nichts entfernt."
    v, u = w.abbau.schritte[k - 1]
    andere = andere_nachbarn(w.netz, w.abbau, k)
    text = f"Schritt {k}: Station {v} fällt weg, gedeckt von ihrer Nachbarstation {u}. "
    if not andere:
        return text + f"Außer {u} hat Station {v} keine übrige Nachbarstation."
    wort = "Station" if len(andere) == 1 else "Stationen"
    return text + f"Station {u} ist auch mit den übrigen Nachbarn von {v} verbunden ({wort} {stationen_text(andere)})."


def verdict_abbau(w: Netzwerte, k: int) -> tuple[str, str]:
    """Verdikt nach Abbauschritt k."""
    anzahl = len(w.abbau.schritte)
    uebrig = w.stationen - k
    if k < anzahl:
        return "info", f"Nach Schritt {k} sind {uebrig} von {w.stationen} Stationen übrig. Es geht noch weiter."
    if w.abbau.zerlegbar:
        return "success", (f"**Bis auf eine Station abgebaut** (Station {w.abbau.rest[0]}). Das Netz ist zerlegbar, also reicht ein Jäger.")
    return "warning", (f"**Hier bleibt der Abbau hängen.** Übrig sind die Stationen {stationen_text(w.abbau.rest)}; keine davon hat eine Nachbarstation, "
                       "die mit allen ihren übrigen Nachbarn verbunden ist. Das Netz ist nicht zerlegbar, also reicht ein Jäger nicht.")


# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

def verdict_kern(w: Netzwerte) -> tuple[str, str]:
    """Antwort für das gewählte Netz aus Abbauprobe und Rückwärtsrechnung; widersprechen sie sich, ist das ein Fehler."""
    name = C.TABELLEN_NAMEN[w.schluessel]
    bester = w.loesung.bester_start()
    if w.abbau.zerlegbar != (bester is not None):
        return "error", f"**{name}:** Abbauprobe und Rückwärtsrechnung widersprechen sich. Bitte melden."
    if bester is not None:
        c, runden = bester
        schritte = len(w.abbau.schritte)
        return "success", (f"**Ja, hier reicht ein Jäger** ({name}). Das Netz lässt sich in {schritte} Schritten bis auf eine Station abbauen, und die "
                           f"Rückwärtsrechnung sagt dasselbe: Beim besten Start (Station {c}) fällt der Fang in höchstens {runden_text(runden)}.")
    return "warning", (f"**Nein, hier nicht** ({name}). Der Abbau bleibt bei den Stationen {stationen_text(w.abbau.rest)} hängen, und die "
                       f"Rückwärtsrechnung lässt {w.loesung.offen} von {w.loesung.stellungen} Stellungen offen.")


def tabelle_netze() -> tuple[list, list]:
    """(Kopf, Zeilen) aller Netze, auch der drei ohne Bild."""
    kopf = ["Netz", "Stationen", "Strecken", "Ein Jäger reicht", "Runden beim besten Start", "Beim Abbau übrig"]
    zeilen = []
    for schluessel, name in C.TABELLEN_NAMEN.items():
        w = netzwerte(schluessel)
        bester = w.loesung.bester_start()
        rest = "1 Station" if w.abbau.zerlegbar else f"{len(w.abbau.rest)} Stationen"
        zeilen.append([name, str(w.stationen), str(w.strecken), "ja" if bester else "nein", str(bester[1]) if bester else "–", rest])
    return kopf, zeilen


def tabelle_zaehlung() -> tuple[list, list]:
    """(Kopf, Zeilen) der Zählung bis 8 Stationen aus frw_constants.ZAEHLUNG."""
    kopf = ["Stationen", "Netze", "ein Jäger reicht", "davon chordal", "längste Fangzeit beim besten Start (Runden)"]
    zeilen = [[str(n), str(a), str(b), str(c), str(d)] for n, (a, b, c, d) in C.ZAEHLUNG.items() if n >= 2]
    return kopf, zeilen
