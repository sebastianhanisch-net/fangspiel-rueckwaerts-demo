"""Stadtplan-Bild und PDF-Zeichnung: Formen, Farben, Beschriftungen, feste Achsen, entfernte Stationen, Pfeile."""

import frw_constants as C
import frw_evaluation as ev
import frw_netz as N
import frw_pdf_export as P
import frw_plot as V

NETZ = N.stadt(3, 4, 37)
POS = N.gitter_positionen(3, 4)


def spur(fig, name):
    return next(t for t in fig.data if t.name == name)


def texte(fig):
    return [a.text for a in fig.layout.annotations if a.text]


def test_hunter_is_a_blue_square():
    fig = V.stadtplan(NETZ, POS, jaeger=(4,))
    assert spur(fig, "Jäger").marker.symbol == "square" and spur(fig, "Jäger").marker.color == V.FARBE_JAEGER
    assert texte(fig) == ["Jäger"]
    assert len(spur(fig, "Station").x) == 12 and list(spur(fig, "Station").text) == [str(i) for i in range(12)]


def test_fixed_axes_equal_scale_no_drag():
    fig = V.stadtplan(NETZ, POS)
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
    assert fig.layout.yaxis.scaleanchor == "x" and fig.layout.yaxis.scaleratio == 1 and fig.layout.dragmode is False


def test_removed_stations_arrows_rest_streets_and_labels():
    fig = V.stadtplan(NETZ, POS, grau=(3,), pfeile=[(3, 2)], markiert=[(0, 1)], markiert_name="Strecken im Rest", beschriftung={3: "Schritt 1"})
    assert len(spur(fig, "Station").x) == 11 and list(spur(fig, "Entfernte Station").text) == ["3"]
    assert "Schritt 1" in texte(fig)
    assert any(a.showarrow and a.arrowcolor == V.FARBE_PFEIL for a in fig.layout.annotations)
    assert spur(fig, "Strecken im Rest").line.dash == "dashdot"


def test_house_positions_draw_all_labels():
    netz = ev.netz_fuer(C.NETZ_HAUS)
    fig = V.stadtplan(netz, ev.positionen(C.NETZ_HAUS), beschriftung={v: "offen" for v in range(5)})
    assert texte(fig).count("offen") == 5


def test_pdf_report_with_both_pictures_and_a_short_arrow():
    netz = ev.netz_fuer(C.NETZ_DREIECK)
    plan = dict(netz=netz, positionen=ev.positionen(C.NETZ_DREIECK), jaeger=(1,), grau=(0, 3), pfeile=[(0, 1), (3, 2)], markiert=[(1, 2)],
                beschriftung={0: "Schritt 1", 5: "2 Runden"})
    daten = P.bericht("Titel – „Ü“ →", zeilen=[("a", 1)], plaene=[("Eins", plan, "Legende", "**Ja** ≤ 3"), ("Zwei", plan, "", "")],
                      tabellen=[("T", ["x", "y"], [["1", "2"]])], fussnote="Fuß")
    assert daten[:5] == b"%PDF-" and len(daten) > 2000
    assert P.latin1("**a** – → ∞ ≤ „x“ 漢") == 'a - -> unendlich <= "x" ?'
    assert P._rgb("#1f6fd1") == (31, 111, 209) and P._rgb("rgba(242,142,43,0.30)") == (242, 142, 43)

    pdf = P.FPDF()
    pdf.add_page()
    P._pfeil(pdf, (10, 10), (11, 10))                  # zu kurz für einen Pfeil: keine Ausnahme
    P.zeichne_plan(pdf, (1, []), [(0, 0)], jaeger=(0,))
