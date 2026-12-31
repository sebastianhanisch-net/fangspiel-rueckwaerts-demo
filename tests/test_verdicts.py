"""Verdikte und Texte an den Häusern und am Dreiecksgitter: jeder Zweig und jede Zahl im Text."""

import dataclasses

import frw_constants as C
import frw_evaluation as ev
from frw_loeser import loese


def test_computing_verdict_on_the_house_with_brace(haus_mit):
    l = loese(haus_mit)
    assert ev.verdict_rechnen(l, 0)[0] == "info"
    art, text = ev.verdict_rechnen(l, 1)
    assert art == "success" and "Station 3" in text and "höchstens 1 Runde." in text and "späteren Schritten" in text
    art, text = ev.verdict_rechnen(l, 2)
    assert art == "success" and "späteren Schritten" not in text


def test_computing_verdict_no_only_after_a_step_without_news(haus_ohne):
    l = loese(haus_ohne)
    for t, fertig in ((0, 5), (1, 17), (2, 19)):
        art, text = ev.verdict_rechnen(l, t)
        assert art == "info" and f"{fertig} von 25" in text
    art, text = ev.verdict_rechnen(l, 3)
    assert art == "warning" and "Schritt 3" in text and "6 von 25" in text and "Ein Jäger reicht nicht" in text


def test_station_labels_and_sentences(haus_ohne):
    l = loese(haus_ohne)
    assert ev.stations_schilder(l, 0, 0) == {0: "0 Runden", 1: "offen", 2: "offen", 3: "offen", 4: "offen"}
    assert ev.stations_schilder(l, 0, 1) == {0: "0 Runden", 1: "1 Runde (neu)", 2: "offen", 3: "1 Runde (neu)", 4: "offen"}
    assert ev.stations_schilder(l, 0, 3) == {0: "0 Runden", 1: "1 Runde", 2: "offen", 3: "1 Runde", 4: "2 Runden"}
    assert "noch 1 von 5 Stationen" in ev.station_text(l, 0, 3)
    voll = loese(ev.netz_fuer(C.NETZ_HAUS_QUER))
    text = ev.station_text(voll, 3, 2)
    assert "jede Station des Flüchtigen fertig" in text and "höchstens 1 Runde" in text


def test_hint_when_the_computation_runs_longer_than_the_best_start():
    dreieck = loese(ev.netz_fuer(C.NETZ_DREIECK))
    assert "braucht 5 Schritte" in ev.schritte_hinweis(dreieck) and "nur 3 Runden" in ev.schritte_hinweis(dreieck)
    assert "braucht 2 Schritte" in ev.schritte_hinweis(loese(ev.netz_fuer(C.NETZ_HAUS_QUER)))  # 2 gegen 1 Runde
    assert ev.schritte_hinweis(loese(ev.netz_fuer(C.NETZ_HAUS))) == ""


def test_dismantling_text_and_verdict():
    w = ev.netzwerte(C.NETZ_HAUS_QUER)
    assert ev.abbau_text(w, 0) == "Noch ist nichts entfernt."
    assert ev.abbau_text(w, 1) == ("Schritt 1: Station 0 fällt weg, gedeckt von ihrer Nachbarstation 1. "
                                   "Station 1 ist auch mit den übrigen Nachbarn von 0 verbunden (Station 3).")
    assert "Außer 4 hat Station 3 keine übrige Nachbarstation." in ev.abbau_text(w, 4)
    assert ev.verdict_abbau(w, 0) == ("info", "Nach Schritt 0 sind 5 von 5 Stationen übrig. Es geht noch weiter.")
    assert ev.verdict_abbau(w, 3)[0] == "info" and "sind 2 von 5" in ev.verdict_abbau(w, 3)[1]
    art, text = ev.verdict_abbau(w, 4)
    assert art == "success" and "(Station 4)" in text


def test_dismantling_gets_stuck_on_the_house_and_on_the_example_plan():
    art, text = ev.verdict_abbau(ev.netzwerte(C.NETZ_HAUS), 1)
    assert art == "warning" and "Stationen 0, 1, 2, 3;" in text
    assert "verbunden ist. Das Netz ist nicht zerlegbar" in text
    w = ev.netzwerte(C.NETZ_PLAN)
    art, text = ev.verdict_abbau(w, 6)
    assert art == "warning" and "0, 1, 2, 4, 5, 6" in text
    assert "(Stationen 1, 6" not in ev.abbau_text(w, 1) and ev.abbau_text(w, 1).startswith("Schritt 1: Station 3 fällt weg")


def test_core_question_for_all_four_networks():
    art, text = ev.verdict_kern(ev.netzwerte(C.NETZ_DREIECK))
    assert art == "success" and "in 11 Schritten" in text and "(Station 1)" in text and "höchstens 3 Runden" in text
    art, text = ev.verdict_kern(ev.netzwerte(C.NETZ_PLAN))
    assert art == "warning" and "0, 1, 2, 4, 5, 6" in text and "66 von 144" in text
    art, text = ev.verdict_kern(ev.netzwerte(C.NETZ_HAUS))
    assert art == "warning" and "6 von 25" in text
    art, text = ev.verdict_kern(ev.netzwerte(C.NETZ_HAUS_QUER))
    assert art == "success" and "höchstens 1 Runde." in text


def test_core_question_reports_a_contradiction_as_an_error():
    w = ev.netzwerte(C.NETZ_HAUS)
    kaputt = dataclasses.replace(w, abbau=ev.netzwerte(C.NETZ_HAUS_QUER).abbau)
    assert ev.verdict_kern(kaputt)[0] == "error"


def test_table_of_all_networks():
    kopf, zeilen = ev.tabelle_netze()
    assert len(kopf) == 6 and [z[0] for z in zeilen] == list(C.TABELLEN_NAMEN.values())
    nach_name = {z[0]: z[1:] for z in zeilen}
    assert nach_name["Dreiecksgitter"] == ["12", "23", "ja", "3", "1 Station"]
    assert nach_name["Beispielplan"] == ["12", "13", "nein", "–", "6 Stationen"]
    assert nach_name["Haus"] == ["5", "6", "nein", "–", "4 Stationen"]
    assert nach_name["Haus mit Querstrebe"] == ["5", "7", "ja", "1", "1 Station"]
    assert nach_name["Gitter 3 × 4"] == ["12", "17", "nein", "–", "12 Stationen"]
    assert nach_name["Rad (Ring aus 8 plus Mitte)"] == ["9", "16", "ja", "1", "1 Station"]
    assert nach_name["Ring aus 8"] == ["8", "8", "nein", "–", "8 Stationen"]


def test_counting_table():
    kopf, zeilen = ev.tabelle_zaehlung()
    assert len(kopf) == 5 and len(zeilen) == 7
    assert zeilen[0] == ["2", "1", "1", "1", "1"] and zeilen[-1] == ["8", "11117", "3791", "1614", "4"]
