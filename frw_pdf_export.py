"""PDF-Bericht der aktuellen Ansicht (fpdf2, Standardschrift): Titel, Stadtplan-Zeichnungen, Kennzahlen, Verdikte, Tabellen.
Erst auf Klick erzeugt. Kennt kein bestimmtes Netz; Farben und Formen wie im Stadtplan-Bild."""

import math

from fpdf import FPDF

from frw_plot import FARBE_GRAU, FARBE_JAEGER, FARBE_MARKIERT, FARBE_PFEIL, FARBE_STATION_RAND

# Zeichen, die die Standardschrift (Latin-1) nicht kennt
ERSATZ = {"→": "->", "∞": "unendlich", "≤": "<=", "≥": ">=", "−": "-", "–": "-", "—": "-", "„": '"', "“": '"', "”": '"', "’": "'", "×": "x", "…": "..."}
PLAN_BREITE = 120.0      # mm
PLAN_HOEHE = 85.0


def latin1(text: str) -> str:
    text = str(text).replace("**", "")
    for alt, neu in ERSATZ.items():
        text = text.replace(alt, neu)
    return text.encode("latin-1", "replace").decode("latin-1")


def _rgb(farbe: str):
    if farbe.startswith("#"):
        return tuple(int(farbe[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(int(float(t)) for t in farbe[farbe.index("(") + 1:farbe.index(")")].split(",")[:3])


def _pfeil(pdf, von, nach, abstand=5.5):
    """Pfeil von `von` nach `nach` (Punkte in mm), an beiden Enden um `abstand` gekürzt, mit dreieckiger Spitze."""
    dx, dy = nach[0] - von[0], nach[1] - von[1]
    lang = math.hypot(dx, dy)
    if lang <= 2 * abstand:
        return
    ex, ey = dx / lang, dy / lang
    a = (von[0] + ex * abstand, von[1] + ey * abstand)
    b = (nach[0] - ex * abstand, nach[1] - ey * abstand)
    pdf.set_draw_color(*_rgb(FARBE_PFEIL))
    pdf.set_fill_color(*_rgb(FARBE_PFEIL))
    pdf.set_line_width(0.8)
    pdf.line(*a, *b)
    fuss = (b[0] - ex * 3.0, b[1] - ey * 3.0)
    pdf.polygon([b, (fuss[0] - ey * 1.6, fuss[1] + ex * 1.6), (fuss[0] + ey * 1.6, fuss[1] - ex * 1.6)], style="DF")


def zeichne_plan(pdf, netz, positionen, *, jaeger=(), markiert=(), grau=(), pfeile=(), beschriftung=None):
    """Stadtplan an der aktuellen Stelle der Seite (neue Seite, wenn er nicht mehr passt); setzt den Schreibzeiger darunter."""
    xs, ys = [p[0] for p in positionen], [p[1] for p in positionen]
    spanne_x, spanne_y = max(xs) - min(xs) or 1, max(ys) - min(ys) or 1
    massstab = min((PLAN_BREITE - 24) / spanne_x, (PLAN_HOEHE - 24) / spanne_y)
    if pdf.get_y() + spanne_y * massstab + 24 > pdf.h - pdf.b_margin:
        pdf.add_page()
    links, oben = pdf.l_margin + 12, pdf.get_y() + 12

    def ort(v):
        return links + (positionen[v][0] - min(xs)) * massstab, oben + (max(ys) - positionen[v][1]) * massstab

    markiert = [(min(u, v), max(u, v)) for u, v in markiert]
    pdf.set_draw_color(128, 128, 128)
    pdf.set_line_width(0.9)
    for u, v, _ in netz[1]:
        if (u, v) not in markiert:
            pdf.line(*ort(u), *ort(v))
    for u, v in markiert:
        pdf.set_draw_color(*_rgb(FARBE_MARKIERT))
        pdf.set_line_width(1.4)
        pdf.set_dash_pattern(dash=2.5, gap=0.8)
        pdf.line(*ort(u), *ort(v))
    pdf.set_dash_pattern()
    for von, nach in pfeile:
        _pfeil(pdf, ort(von), ort(nach))
    pdf.set_line_width(0.4)

    grau, jaeger = set(grau), set(jaeger)
    pdf.set_font("Helvetica", "B", 9)
    for v in range(netz[0]):
        x, y = ort(v)
        schrift = (17, 17, 17)
        if v in jaeger:
            pdf.set_fill_color(*_rgb(FARBE_JAEGER))
            pdf.set_draw_color(*_rgb(FARBE_JAEGER))
            pdf.rect(x - 4.6, y - 4.6, 9.2, 9.2, style="DF")
            schrift = (255, 255, 255)
        else:
            pdf.set_fill_color(*_rgb(FARBE_GRAU if v in grau else "#ffffff"))
            pdf.set_draw_color(*_rgb(FARBE_STATION_RAND))
            pdf.ellipse(x - 4.2, y - 4.2, 8.4, 8.4, style="DF")
        pdf.set_text_color(*schrift)
        pdf.text(x - pdf.get_string_width(str(v)) / 2, y + 1.2, str(v))
    pdf.set_text_color(17, 17, 17)
    pdf.set_font("Helvetica", "", 8)
    for v in sorted(jaeger):
        x, y = ort(v)
        pdf.text(x - pdf.get_string_width("Jäger") / 2, y - 6.5, "Jäger")
    for v in sorted(beschriftung or {}):
        x, y = ort(v)
        text = latin1(beschriftung[v])
        pdf.text(x - pdf.get_string_width(text) / 2, y + 8.5, text)
    pdf.set_text_color(0, 0, 0)
    pdf.set_draw_color(0, 0, 0)
    pdf.set_y(oben + spanne_y * massstab + 12)


def _tabelle(pdf, kopf, zeilen):
    pdf.set_font("Helvetica", "", 9)
    with pdf.table(text_align="LEFT", line_height=5) as tabelle:
        for reihe in [kopf, *zeilen]:
            zeile = tabelle.row()
            for zelle in reihe:
                zeile.cell(latin1(zelle))


def bericht(titel, *, zeilen=(), plaene=(), tabellen=(), fussnote="") -> bytes:
    """zeilen: (Bezeichnung, Wert); plaene: (Überschrift, Argumente für zeichne_plan als dict, Legende, Verdikt); tabellen: (Überschrift, Kopf, Zeilen)."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 8, latin1(titel), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for name, wert in zeilen:
        pdf.multi_cell(0, 6, latin1(f"{name}: {wert}"), new_x="LMARGIN", new_y="NEXT")
    for ueberschrift, plan, legende, verdikt in plaene:
        pdf.ln(3)
        if pdf.get_y() + PLAN_HOEHE + 20 > pdf.h - pdf.b_margin:
            pdf.add_page()
        pdf.set_font("Helvetica", "B", 11)
        pdf.multi_cell(0, 6, latin1(ueberschrift), new_x="LMARGIN", new_y="NEXT")
        zeichne_plan(pdf, **plan)
        if legende:
            pdf.set_font("Helvetica", "I", 9)
            pdf.multi_cell(0, 5, latin1(legende), new_x="LMARGIN", new_y="NEXT")
        if verdikt:
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, latin1(verdikt), new_x="LMARGIN", new_y="NEXT")
    for ueberschrift, kopf, reihen in tabellen:
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.multi_cell(0, 6, latin1(ueberschrift), new_x="LMARGIN", new_y="NEXT")
        _tabelle(pdf, kopf, reihen)
    if fussnote:
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 9)
        pdf.multi_cell(0, 5, latin1(fussnote), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
