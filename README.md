# Vom Fang aus rückwärts – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fangspiel-rueckwaerts-demo.streamlit.app/)**

Demo der Reihe „Fangen und Entkommen“ (Bereich Spieltheorie) auf der Website „Sebastian Hanisch – Operations Research und Machine Learning“. In einer erfundenen Stadt verfolgt ein **Jäger** einen **Flüchtigen**
über **Stationen** und **Strecken**; beide sehen einander die ganze Zeit. Das Spiel heißt in der Literatur *Cops and Robbers*. Die Demo zeigt an vier kleinen Netzen, wie man ihnen ansieht, ob ein Jäger reicht.
Dass auf manchen Netzen ein Jäger nicht reicht, zeigt die Demo „Ein Jäger reicht nicht immer“; hier geht es um das Warum.

## Kernfrage

Welche Netze schafft ein Jäger allein, und wie sieht man ihnen das an?

Ein Jäger kann den Fang genau dann erzwingen, wenn sich das Netz **Station für Station abbauen** lässt: Man entfernt jeweils eine Station, zu der es eine Nachbarstation gibt, die selbst mit allen übrigen
Nachbarn der ersten verbunden ist, bis eine übrig ist („zerlegbar“). Herausfinden lässt sich dasselbe durch Rückwärtsrechnen vom Fang aus.

**Voraussetzungen:** endliches, zusammenhängendes Netz; der Flüchtige ist immer zu sehen; der Jäger wählt seine Station zuerst; abwechselnd höchstens eine Strecke; Stehenbleiben ist erlaubt.

## Modell

* Stationen und Strecken (ein Netz). Vier Netze mit Bild (Dreiecksgitter, Beispielplan, Haus, Haus mit Querstrebe), drei weitere nur in der Tabelle (Gitter, Rad, Ring). Der Beispielplan ist ein erzeugter Stadtplan (Raster 3 × 4, Zufalls-Seed 37).
* Der Jäger wählt seine Station, **dann** der Flüchtige seine. Je Runde zieht erst der Jäger, dann der Flüchtige, jeder höchstens eine Strecke. Der Flüchtige ist gefangen, wenn der Jäger auf seine Station zieht.
* **Rückwärtsrechnung:** Eine Stellung ist (Station des Jägers, Station des Flüchtigen), der Jäger ist am Zug. Schritt 0 sind die Stellungen auf derselben Station. Jeder weitere Schritt macht die
  Stellungen fertig, in denen der Jäger sofort fängt oder so ziehen kann, dass dem Flüchtigen nur fertige Stellungen bleiben. Die Nummer des Schritts ist die Zahl der Runden bis zum Fang, wenn beide bestmöglich spielen.
* **Abbauregel:** Eine Station darf weg, wenn ein Nachbar von ihr mit all ihren anderen Nachbarn verbunden ist.
* Gleichungen, Satz und Belege stehen im 📐-Expander der App.

## Methodik

* **Rückwärtsrechnung** (`frw_loeser.py`): Runde für Runde über alle n² Stellungen, bei 12 Stationen 144 Stellungen. Live, ohne Vorberechnung.
* **Abbauprobe** (`frw_abbau.py`): kleinste entfernbare Station zuerst, deckende Station mit der kleinsten Nummer; mehrere beste Startstationen: die kleinste Nummer. Nur ganze Zahlen.
* **Zählung** bis 8 Stationen (`tools/frw_messung.py`): alle zusammenhängenden Netze bis auf Umnummerierung, Ergebnis eingefroren in `tools/frw_messung_ergebnis.json`.
* **Satz:** Ein Jäger gewinnt genau auf zerlegbaren Netzen, nach Nowakowski und Winkler sowie Quilliot; zitiert bei J. Chalopin, V. Chepoi, N. Nisse und Y. Vaxès,
  *Cop and robber games when the robber can hide and ride*, arXiv:1001.4457, Abschnitt 1. Die Originalarbeiten sind nicht gelesen.
* **Aufwand:** J. Petr, J. Portier und L. Versteegen, *A faster algorithm for Cops and Robbers*, arXiv:2112.07449, geben für k Jäger ein Verfahren mit O(k·n^(k+2)) an; diese Demo rechnet einfacher.

## Befunde (gemessen, keine Behauptungen)

### Sieben Netze

| Netz | Stationen / Strecken | ein Jäger | neue Stellungen je Schritt ab 0 | offen | Abbau |
|---|---|---|---|---|---|
| Dreiecksgitter 3 × 4 | 12 / 23 | 3 Runden (Start 1) | 12, 46, 12, 22, 34, 18 | 0 | bis auf eine Station |
| Beispielplan | 12 / 13 | nein | 12, 26, 5, 8, 3, 8, 8, 6, 2 | 66 | 6 Stationen weg, 0, 1, 2, 4, 5 und 6 bleiben |
| Haus | 5 / 6 | nein | 5, 12, 2 | 6 | nur das Dach |
| Haus mit Querstrebe | 5 / 7 | 1 Runde (Start 3) | 5, 14, 6 | 0 | bis auf eine Station |
| Gitter 3 × 4 | 12 / 17 | nein | 12, 34 | 98 | keine Station weg |
| Rad (Ring aus 8 plus Mitte) | 9 / 16 | 1 Runde (Start Mitte) | 9, 32, 40 | 0 | bis auf eine Station |
| Ring aus 8 | 8 / 8 | nein | 8, 16 | 40 | keine Station weg |

Test: `test_the_seven_networks_of_the_tables`.

* Auf dem Dreiecksgitter dauert der Fang je nach Startstation des Jägers (0 bis 11) 4, 3, 4, 5, 4, 3, 3, 4, 5, 4, 3, 4 Runden. Die Rechnung braucht 5 Schritte, der beste Start nur 3 Runden,
  weil auch die Stellungen mit ungünstigem Jäger mitgerechnet werden (`test_triangle_grid_catch_time_per_start_and_more_steps_than_rounds`).
* Auf dem Beispielplan bleiben nach dem Abbau die zwei Viererringe mit den Stationen 0, 1, 2, 4, 5 und 6 stehen, auch wenn man mit der größten Nummer beginnt
  (`test_on_the_example_plan_the_two_squares_remain`).

### Zählung bis 8 Stationen

Alle 12113 zusammenhängenden Netze mit bis zu 8 Stationen (bis auf Umnummerierung). Rückwärtsrechnung und Abbauprobe geben auf jedem dieselbe Antwort, und die Reihenfolge des Abbauens (kleinste oder größte Nummer
zuerst) ändert die Antwort nicht. In dieser Zählung schafft ein Jäger jedes chordale Netz (jeder Rundweg aus vier oder mehr Stationen hat eine Abkürzung), aber auch Netze, die nicht chordal sind.

| Stationen | Netze | ein Jäger reicht | davon chordal | längste Fangzeit beim besten Start (Runden) |
|---|---|---|---|---|
| 2 | 1 | 1 | 1 | 1 |
| 3 | 2 | 2 | 2 | 1 |
| 4 | 6 | 5 | 5 | 2 |
| 5 | 21 | 16 | 15 | 2 |
| 6 | 112 | 68 | 58 | 3 |
| 7 | 853 | 403 | 272 | 3 |
| 8 | 11117 | 3791 | 1614 | 4 |

Die Summe von 12113 enthält außerdem das Netz aus einer einzigen Station. Tests: `test_the_counts_in_app_and_readme_match_the_frozen_run`, `test_counts_up_to_seven_stations_recomputed_from_the_atlas`
(bis 7 vollständig neu gerechnet), `test_sample_of_the_eight_station_networks` (bei 8 eine Stichprobe von 120 Netzen).

### Weitere Befunde

| Frage | Befund | Test (`tests/test_claims.py`) |
|---|---|---|
| Längste Fangzeit beim besten Start bei 7 und 8 Stationen | 3 und 4 Runden, also n − 4; dass der Jäger ab 7 Stationen vom besten Startplatz aus höchstens n − 4 Runden braucht, geben N. Komarov und P. Winkler, arXiv:1308.4715, Einleitung, als Ergebnis der Literatur wieder | `test_from_seven_stations_at_most_n_minus_4_rounds` |
| Wirkt eine zusätzliche Strecke nur in eine Richtung? | Nein. 7 Stationen: von 8361 Paaren aus Netz und fehlender Strecke 842-mal von „nicht“ zu „schafft er“, 754-mal umgekehrt | `test_counts_up_to_seven_stations_recomputed_from_the_atlas` |
| Stadtpläne aus 12 Stationen (Raster 3 × 4, Zufalls-Seed 1 bis 40) | Keinen davon schafft ein Jäger | `test_no_city_plan_of_seed_1_to_40_is_won_by_one_hunter` |
| Stadtpläne Seed 1 bis 200, je Feld höchstens eine Querstrecke zusätzlich | ein Jäger schafft 2 Pläne ohne Querstrecken, mit 2, 4 und 6 Querstrecken 7, 16 und 46 (von 200; nur für diese Bauweise und diese Seeds, auf anderen Plänen fallen die Zahlen anders aus, bei 0 bis 4 Querstrecken stark) | `test_city_plans_with_extra_cross_streets` |
| Stellungen auf dem Beispielplan | 144 Stellungen (12 × 12), alles live | `test_one_hunter_positions_of_the_example_plan` |

## Ehrliche Grenzen

* Ein Jäger, und der Flüchtige ist immer zu sehen. Mehrere Jäger sind das Thema der Demo „Mehrere Jäger“, der unsichtbare Flüchtige das der Demo „Das Netz räumen“.
* „Genau dann“ ist der Satz aus der Literatur; selbst nachgezählt ist er nur bis 8 Stationen.
* Die Abbauprobe nennt nicht die Zahl der Runden bis zum Fang.
* Der Flüchtige spielt in der Rechnung bestmöglich; ein Mensch macht Fehler.
* Kleine, erfundene Netze; kein Netz-Editor.

## Verifikation

103 Tests (`pytest tests`).

* **Kern:** Handrechnung an den zwei Häusern (Stellungen je Schritt, offene Stellungen, Abbaufolge), Gleichstandsregeln, Randfälle (eine und zwei Stationen, getrennte Stationen).
* **Orakel 1:** `tests/test_oracle_zerlegbar.py` probiert alle Abbaureihenfolgen aus (Python-Mengen) auf allen 996 zusammenhängenden Netzen bis 7 Stationen aus dem Atlas von networkx.
* **Orakel 2:** `tests/test_oracle_vorwaerts.py` vergleicht die Ränge mit einer rekursiven Vorwärtssuche mit Rundenzähler auf 200 Zufallsnetzen bis 7 Stationen und prüft, dass Umnummerieren nichts ändert.
* **Zahlen:** die Messzahlen dieser Seite und der App prüft `tests/test_claims.py`; die Zählung für 8 Stationen nur gegen die eingefrorene Datei und eine Stichprobe.
* **Oberfläche:** AppTest (jeder Schnellstart-Knopf, jeder Regler an beiden Grenzen, Permalink, PDF), Layout, Footer, Laufzeit-Importe, Bild und PDF.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `frw_loeser.py` | Rückwärtsrechnung für einen Jäger, mit Rang je Stellung |
| `frw_abbau.py` | Abbauprobe |
| `frw_netz.py` | Netze: Gitter, Dreiecksgitter, Haus, Rad, Ring, Stadtplan-Erzeuger |
| `frw_rng.py` | SplitMix64 (einzige Zufallsquelle) |
| `frw_evaluation.py` | Netzwerte, Texte, Verdikte, Tabellen |
| `frw_plot.py` | Stadtplan-Bild (Plotly, Achsen fest) |
| `frw_pdf_export.py` | PDF-Bericht mit gezeichneten Netzen (fpdf2) |
| `frw_presets.py` | Permalink, Schnellstart, Regler-Stände |
| `frw_constants.py` | Netze, Schnellstart, Zahlen der Zählungen |
| `frw_layout.py` | Fester Kopf (Stylesheet) |
| `modul_frisch.py` | Geänderte Hilfsmodule nach einem Update neu laden |
| `tools/frw_messung.py`, `tools/frw_messung_ergebnis.json` | Erzeugt die Zählungen; eingefrorenes Ergebnis |
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Lauf |
| `.streamlit/config.toml` | Streamlit-Einstellungen |
| `requirements.txt` / `requirements-dev.txt` | Laufzeit / zusätzlich pytest und networkx |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Kein Netz-Regler und kein Netz-Editor: Die Netze wählt der Schnellstart.
* Keine Klicks ins Diagramm.
* Keine Mehr-Jäger-Rechnung (Demo „Mehrere Jäger“).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Zählungen neu erzeugen (rund eine Minute): `python tools/frw_messung.py`.

Gebaut mit Streamlit, Plotly und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html).
