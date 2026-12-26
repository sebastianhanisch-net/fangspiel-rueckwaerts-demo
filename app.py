"""Vom Fang aus rückwärts - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Welche Netze schafft ein Jäger allein? Zwei Wege zur Antwort: das Netz Station für Station abbauen, oder vom Fang aus alle Stellungen rückwärts fertig rechnen
(Cops and Robbers, ein Jäger, Flüchtiger immer zu sehen). Abbau und Rückwärtsrechnung laufen live; die Zählungen sind eingefroren.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pandas  # noqa: F401  früh geladen, damit kein Lauf beim Kaltstart ein halb geladenes Modul sieht
import streamlit as st

import frw_constants as C
import frw_evaluation as ev
from frw_abbau import reststrecken
from frw_layout import dunkles_design, kopf_css
from frw_pdf_export import bericht
from frw_plot import stadtplan
from frw_presets import (
    ansicht_schluessel,
    ansicht_vorbereiten,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Vom Fang aus rückwärts – Sebastian Hanisch", layout="wide")

# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in frw_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔙 Vom Fang aus rückwärts")

st.markdown(
    """
Fahndung in einer erfundenen Stadt: Ein **Jäger** verfolgt einen **Flüchtigen** über **Stationen** und **Strecken**, und beide sehen einander die ganze Zeit (Fachname des Spiels:
*Cops and Robbers*). Welche Netze schafft ein Jäger allein, und wie sieht man ihnen das an? Zwei Wege führen zur selben Antwort: das Netz **Station für Station abbauen**, oder **vom Fang aus
rückwärts** rechnen. Weiter unten folgen **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert das Abbauen und das Rückwärtsrechnen", expanded=True):
    st.markdown(
        """
1. **Spiel:** Erst wählt der Jäger seine Station, dann der Flüchtige seine. Je Runde zieht erst der Jäger, dann der Flüchtige, jeder höchstens eine Strecke. Stehenbleiben ist erlaubt.
   Gefangen ist der Flüchtige, wenn der Jäger auf seine Station zieht.
2. **Abbauen:** Eine Station darf weg, wenn es eine Nachbarstation gibt, die selbst mit allen übrigen Nachbarn von ihr verbunden ist. Bleibt am Ende eine einzige Station übrig, heißt das Netz
   *zerlegbar*. Ein Jäger kann den Fang genau dann erzwingen, wenn das Netz zerlegbar ist.
3. **Rückwärtsrechnen:** Eine Stellung ist „Jäger auf Station x, Flüchtiger auf Station y, der Jäger ist am Zug“. Schritt 0 sind die Stellungen mit x = y: gefangen. Schritt 1 macht jede
   Stellung fertig, in der der Jäger sofort fängt oder so ziehen kann, dass der Flüchtige danach nur noch in Stellungen ausweichen kann, die fertig sind. So geht es weiter, bis ein Schritt
   nichts Neues mehr bringt. Die Nummer des Schritts ist die Zahl der Runden bis zum Fang, wenn beide bestmöglich spielen.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das gewählte Netz ist hervorgehoben

netz_wahl = st.session_state["netz_wahl"]
w = ev.netzwerte(netz_wahl)
positionen = ev.positionen(netz_wahl)
n = w.stationen
anzahl = len(w.abbau.schritte)
grenzen = ev.regler_grenzen(w)
ansicht_vorbereiten(netz_wahl, grenzen)

st.markdown(f"## 🎯 Das Netz: {C.NETZ_NAMEN[netz_wahl]}")
st.caption(f"{n} Stationen, {w.strecken} Strecken. Ein anderes Netz wählen Sie oben in der Seitenleiste unter „Schnellstart“.")

reiter_abbau, reiter_rechnen = st.tabs(["Netz abbauen", "Rückwärts rechnen"])

# --- Netz abbauen ----------------------------------------------------------------------------------------------------------------------------

with reiter_abbau:
    if anzahl > 0:
        k = st.slider("Abbauschritt", 0, anzahl, key=ansicht_schluessel("abbau", netz_wahl),
                      help="Nach so vielen Schritten wird das Netz gezeigt. Schieben Sie auf 0 zurück, um von vorn abzubauen.")
    else:
        k = 0
        st.caption("In diesem Netz lässt sich keine Station entfernen.")
    entfernt = w.abbau.entfernt_bis(k)
    a1, a2 = st.columns(2)
    a1.metric("Entfernte Stationen", k)
    a2.metric("Übrige Stationen", n - k)
    bild_abbau = dict(netz=w.netz, positionen=positionen, grau=entfernt, pfeile=list(w.abbau.schritte[:k]),
                      markiert=reststrecken(w.netz, entfernt) if k else [], beschriftung={v: f"Schritt {i + 1}" for i, v in enumerate(entfernt)})
    st.plotly_chart(stadtplan(**bild_abbau, markiert_name="Strecken im Rest"), width="stretch", key="bild_abbau", config={"displayModeBar": False})
    legende_abbau = ("Graue Kreise: entfernte Stationen, mit der Nummer ihres Abbauschritts. Der Pfeil zeigt von der entfernten Station zu der Nachbarstation, die sie deckt. "
                     "Ab Schritt 1 sind die Strecken zwischen den übrigen Stationen als Strich-Punkt-Linie hervorgehoben.")
    st.caption(legende_abbau)
    st.markdown(ev.abbau_text(w, k))
    art_abbau, text_abbau = ev.verdict_abbau(w, k)
    getattr(st, art_abbau)(text_abbau)

# --- Rückwärts rechnen ---------------------------------------------------------------------------------------------------------------------

with reiter_rechnen:
    loesung = w.loesung
    r1, r2 = st.columns(2)
    t = r1.slider("Rückwärtsschritt", 0, loesung.letzter_schritt, key=ansicht_schluessel("schritt", netz_wahl),
                  help="Was die Rechnung nach so vielen Schritten weiß. Schritt 0: nur die Stellungen, in denen Jäger und Flüchtiger auf derselben Station stehen.")
    c = r2.selectbox("Station des Jägers", options=list(range(n)), key=ansicht_schluessel("station", netz_wahl),
                     help="Von dieser Station aus zeigt das Bild, wie viele Runden der Jäger noch braucht. Vorgabe: die beste Startstation, sonst Station 0.")
    m1, m2 = st.columns(2)
    m1.metric("Stellungen fertig", f"{loesung.fertig_bis(t)} von {loesung.stellungen}")
    m2.metric("Neu in diesem Schritt", loesung.neu_in(t))
    bild_rechnen = dict(netz=w.netz, positionen=positionen, jaeger=(int(c),), beschriftung=ev.stations_schilder(loesung, int(c), t))
    st.plotly_chart(stadtplan(**bild_rechnen), width="stretch", key="bild_rechnen", config={"displayModeBar": False})
    legende_rechnen = ("Blaues Quadrat: Station des Jägers. Unter jeder Station: die Runden, die der Jäger von seiner Station aus noch braucht, wenn der Flüchtige dort steht "
                       "und der Jäger am Zug ist. „offen“: bis zu diesem Schritt nicht bekannt.")
    st.caption(legende_rechnen)
    st.markdown(ev.station_text(loesung, int(c), t))
    art_rechnen, text_rechnen = ev.verdict_rechnen(loesung, t)
    getattr(st, art_rechnen)(text_rechnen)
    st.caption(f"Neue Stellungen je Schritt ab Schritt 0: {', '.join(str(x) for x in loesung.neu)}. {ev.schritte_hinweis(loesung)}")

sync_query_params(netz_wahl, {"abbau": int(k), "schritt": int(t), "station": int(c)})

# --- PDF unter den Bildern, erzeugt erst auf Klick -----------------------------------------------------------------------------------------

stand_pdf = (netz_wahl, int(k), int(t), int(c))
if st.button("📄 PDF erstellen", key="pdf_knopf"):
    kopf, zeilen = ev.tabelle_netze()
    daten = bericht(
        "Vom Fang aus rückwärts",
        zeilen=[("Netz", C.NETZ_NAMEN[netz_wahl]), ("Stationen", n), ("Strecken", w.strecken), ("Ein Jäger reicht", "ja" if loesung.bester_start() else "nein")],
        plaene=[
            (f"Netz abbauen, Schritt {k} von {anzahl}", bild_abbau, legende_abbau, ev.abbau_text(w, k) + " " + text_abbau),
            (f"Rückwärts rechnen, Schritt {t}, Jäger auf Station {c}", bild_rechnen, legende_rechnen, text_rechnen),
        ],
        tabellen=[("Sieben Netze", kopf, zeilen)],
        fussnote="Demo von Sebastian Hanisch, sebastianhanisch.net. Erfundene Netze; ein Jäger, der Flüchtige ist immer zu sehen.",
    )
    st.session_state["pdf"] = (daten, stand_pdf)
if st.session_state.get("pdf", (None, None))[1] == stand_pdf:
    st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="vom-fang-aus-rueckwaerts.pdf", mime="application/pdf",
                       key="pdf_laden")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Welche Netze schafft ein Jäger allein, und wie sieht man ihnen das an?")
art_kern, text_kern = ev.verdict_kern(w)
getattr(st, art_kern)(text_kern)
st.markdown(
    "Man sieht es dem Netz am Abbau an: Ein Jäger reicht **genau dann**, wenn sich das Netz bis auf eine Station abbauen lässt (zusammenhängendes Netz, Flüchtiger immer zu sehen). "
    "Das ist ein Satz aus der Literatur; "
    f"beide Rechnungen dieser Demo stimmen auf allen {C.NETZE_BIS_8} zusammenhängenden Netzen mit bis zu 8 Stationen (bis auf Umnummerierung) überein."
)
st.markdown("**Sieben Netze im Vergleich**")
kopf, zeilen = ev.tabelle_netze()
st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
st.caption("„Beim Abbau übrig“: Stationen, die nach dem Abbauen noch da sind. Gitter, Rad und Ring haben kein eigenes Bild.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| **Ein Jäger.** | Mit mehreren Jägern wächst die Zahl der Stellungen mit jedem Jäger, und auch Netze, die einer nicht schafft, werden schaffbar. | „Mehrere Jäger“ |
| **Der Jäger sieht den Flüchtigen die ganze Zeit.** | Ohne Sicht gelten Abbauprobe und Rückwärtsrechnung dieser Seite nicht. | „Das Netz räumen“ |
| **Gefragt ist zuerst, ob es geht.** | Die Zahl der Runden bis zum Fang liefert hier die Rückwärtsrechnung, nicht die Abbauprobe. | – |
| **Der Flüchtige spielt bestmöglich.** | Ein Flüchtiger, der Fehler macht, kann auch auf einem Netz gefangen werden, auf dem der Jäger den Fang nicht erzwingen kann. | – |
| **Kleine Netze.** | Dass Abbauen und Gewinnen dasselbe ist, ist selbst nur bis 8 Stationen nachgezählt; für alle endlichen Netze steht es in der Literatur. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein endliches, zusammenhängendes Netz als Graph. Gesucht ist, ob ein Jäger den Fang erzwingen kann, und in wie vielen Runden.

| Symbol | Bedeutung |
|---|---|
| $n$ | Zahl der Stationen |
| $N[v]$ | die Station $v$ und alle Stationen, die eine Strecke mit ihr verbindet |
| $(c, r)$ | Stellung: Jäger auf $c$, Flüchtiger auf $r$, Jäger am Zug |
| $F_t(c)$ | Stationen $r$, deren Stellung $(c, r)$ bis Schritt $t$ fertig ist |
| $R$ | die noch übrigen Stationen beim Abbauen |

**Rückwärtsregel** (drei Zeilen):

$$F_0(c) = \{c\}$$
$$G_t(c') = \{c'\} \cup \{r : N[r] \subseteq F_{t-1}(c')\}$$
$$F_t(c) = F_{t-1}(c) \cup \bigcup_{c' \in N[c]} G_t(c')$$

$G_t(c')$ sind die Stationen, von denen der Flüchtige (er ist am Zug) dem Jäger auf $c'$ nicht entkommt. Die Rechnung endet, sobald ein Schritt nichts Neues bringt.
Der Schritt, in dem $(c, r)$ fertig wird, ist die Zahl der Runden bis zum Fang bei bestem Spiel. Ein Jäger kann den Fang erzwingen, wenn es eine Station $c$ gibt, an der alle $r$ fertig werden.

**Abbauregel.** Aus der Menge $R$ darf $v$ entfernt werden, wenn es eine Station $u \in R$ mit $u \ne v$, $u \in N[v]$ und $N[v] \cap R \subseteq N[u] \cap R$ gibt. Das Netz ist zerlegbar, wenn so bis auf eine Station alles entfernt werden kann.

**Satz.** Ein Jäger kann den Fang genau dann erzwingen, wenn das Netz zerlegbar ist (nach Nowakowski und Winkler sowie Quilliot; zitiert bei J. Chalopin, V. Chepoi, N. Nisse und Y. Vaxès,
*Cop and robber games when the robber can hide and ride*, arXiv:1001.4457, Abschnitt 1; die Originalarbeiten sind nicht gelesen).

**Von Hand: das Haus ohne Querstrebe.** Der Flüchtige bleibt im Quadrat und stellt sich nach jedem Jägerzug auf die dem Jäger gegenüberliegende Ecke. Steht der Jäger auf dem Dach (Station 4),
behandelt der Flüchtige ihn, als stünde er auf Station 2: Legt man das Dach auf Station 2, bleiben alle Strecken erhalten, also ist jeder Schritt des Jägers auch ein Schritt im Quadrat.

**Aufwand.** J. Petr, J. Portier und L. Versteegen (*A faster algorithm for Cops and Robbers*, arXiv:2112.07449) geben für $k$ Jäger ein Verfahren mit Aufwand $O(k \cdot n^{k+2})$ an.
Diese Demo rechnet einfacher, Schritt für Schritt über alle $n^2$ Stellungen; bei 12 Stationen sind das 144.
"""
    )
    st.markdown("**Eigene Zählung** über alle zusammenhängenden Netze mit 2 bis 8 Stationen (bis auf Umnummerierung):")
    kopf_z, zeilen_z = ev.tabelle_zaehlung()
    st.table([dict(zip(kopf_z, zeile)) for zeile in zeilen_z])
    paare, ja, nein = C.STRECKE_MEHR_7
    st.markdown(
        rf"""
* *Chordal* heißt: Jeder Rundweg aus vier oder mehr Stationen hat eine Abkürzung. In dieser Zählung schafft ein Jäger jedes chordale Netz, aber auch Netze, die nicht chordal sind (bei 8 Stationen sind {C.ZAEHLUNG[8][2]} der {C.ZAEHLUNG[8][1]} geschafften Netze chordal).
* Eine Strecke mehr wirkt in beide Richtungen: Von {paare} Paaren aus einem Netz mit 7 Stationen und einer fehlenden Strecke wird durch die Strecke {ja}-mal aus „nicht“ ein „schafft er“ und {nein}-mal aus „schafft er“ ein „nicht“.
* Ab 7 Stationen braucht der Jäger auf zerlegbaren Netzen vom besten Startplatz aus höchstens $n - 4$ Runden (als Ergebnis aus der Literatur wiedergegeben bei N. Komarov und P. Winkler, arXiv:1308.4715, Einleitung). In der Zählung: höchstens 3 Runden bei 7 und höchstens 4 bei 8 Stationen.
* Stadtpläne aus 12 Stationen (Raster 3 × 4, Zufalls-Seed 1 bis {C.DIAGONALEN_SEEDS}), dazu je Feld höchstens eine Querstrecke: Ein Jäger schafft ohne Querstrecken {C.DIAGONALEN[0]} Pläne, mit 2, 4 und 6 Querstrecken {C.DIAGONALEN[2]}, {C.DIAGONALEN[4]} und {C.DIAGONALEN[6]} (jeweils von {C.DIAGONALEN_SEEDS}). Das gilt nur für diese Bauweise und diese Seeds; auf anderen Plänen fallen die Zahlen anders aus, bei 0 bis 4 Querstrecken stark.
* Dieselbe Rechnung vom Ende her löst Schach-Endspiele: [Endspiel-Tablebase: König+Turm gegen König](https://sebastianhanisch-endgame-tablebase-demo.streamlit.app/).
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html)."
)
