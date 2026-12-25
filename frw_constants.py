"""Konstanten: die Netze, der Schnellstart und die Zahlen der Zählungen, die die App nennt (tests/test_claims.py prüft sie, tools/frw_messung.py erzeugt sie)."""

# Netz der Voreinstellung und Beispielplan (Gitter 3 mal 4, Zufalls-Seed 37)
ZEILEN, SPALTEN, PLAN_SEED = 3, 4, 37
DIAGONALEN_SEEDS = 200           # Stadtpläne (Zufalls-Seed 1 bis 200) für den Versuch mit zusätzlichen Querstrecken

NETZ_DREIECK, NETZ_PLAN, NETZ_HAUS, NETZ_HAUS_QUER = "dreieck", "plan", "haus", "hausquer"
NETZ_NAMEN = {NETZ_DREIECK: "Dreiecksgitter", NETZ_PLAN: "Beispielplan", NETZ_HAUS: "Haus", NETZ_HAUS_QUER: "Haus mit Querstrebe"}
DEFAULT_NETZ = NETZ_DREIECK
# weitere Netze, die nur in der Tabelle stehen
NETZ_GITTER, NETZ_RAD, NETZ_RING = "gitter", "rad", "ring"
TABELLEN_NAMEN = {**NETZ_NAMEN, NETZ_GITTER: "Gitter 3 × 4", NETZ_RAD: "Rad (Ring aus 8 plus Mitte)", NETZ_RING: "Ring aus 8"}

PRESETS = {
    "Dreiecksgitter": {"netz": NETZ_DREIECK},
    "Beispielplan": {"netz": NETZ_PLAN},
    "Haus": {"netz": NETZ_HAUS},
    "Haus mit Querstrebe": {"netz": NETZ_HAUS_QUER},
}
PRESET_HELP = {
    "Dreiecksgitter": "12 Stationen, 23 Strecken: ein Raster 3 × 4 mit einer Querstrecke in jedem Feld.",
    "Beispielplan": "12 Stationen, 13 Strecken: ein erfundener Stadtplan (Zufalls-Seed 37).",
    "Haus": "Ein Quadrat mit Dach: 5 Stationen, 6 Strecken.",
    "Haus mit Querstrebe": "Dasselbe Haus mit einer Strecke mehr, der Querstrebe 1–3.",
}

# Zählung: alle zusammenhängenden Netze bis 8 Stationen (bis auf Umnummerierung).
# Je Stationenzahl: (Netze, ein Jäger reicht, davon chordal, längste Fangzeit beim besten Start in Runden)
ZAEHLUNG = {
    1: (1, 1, 1, 0),
    2: (1, 1, 1, 1),
    3: (2, 2, 2, 1),
    4: (6, 5, 5, 2),
    5: (21, 16, 15, 2),
    6: (112, 68, 58, 3),
    7: (853, 403, 272, 3),
    8: (11117, 3791, 1614, 4),
}
NETZE_BIS_8 = 12113
# eine Strecke mehr, Netze mit 7 Stationen: (Paare aus Netz und fehlender Strecke, danach reicht ein Jäger, danach reicht er nicht mehr)
STRECKE_MEHR_7 = (8361, 842, 754)
# Stadtpläne mit zusätzlichen Querstrecken: {Zahl der Querstrecken: Pläne, die ein Jäger schafft} von DIAGONALEN_SEEDS
DIAGONALEN = {0: 2, 2: 7, 4: 16, 6: 46}
