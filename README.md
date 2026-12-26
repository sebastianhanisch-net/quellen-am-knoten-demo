# Quellen am Knoten – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-quellen-am-knoten-demo.streamlit.app/)**

Stück 1 der Reihe „Quelle aus Touren“ für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Wurzel der Reihe: Ein Knoten mit Warteschlange, dessen **Quelle ausgetauscht** wird.
Die Nachfolger (Verspätung, Flotte statt Strom, zwei Quellen an einem Knoten) heben je eine Annahme dieses Stücks auf.

## Warum dieses Problem

Tourenplanung, Fahrplan und Warteschlange stehen oft getrennt nebeneinander: Die Tour sagt, *wann* Fahrzeuge ankommen, die Warteschlange rechnet meist mit zufälligen Ankünften. Dieses Stück fragt bei **gleicher Tagesmenge**:
Wie lange wartet ein Fahrzeug am Knoten, wenn die Ankünfte (a) zufällig kommen (Poisson), (b) pünktlich im Takt (**Einzelfahrplan**) oder (c) als **Pulks** von *m* Fahrzeugen zugleich (**Pulk-Fahrplan**)?
Und ab welcher Pulkgröße **m\*** wartet der Fahrplan länger als der Zufall? **Alle Anlagenwerte sind angenommen**; nichts ist an einer Anlage gemessen.

**Abgrenzung (nicht wiederholen, verlinken):**
* [`mg1-kingman-demo`](https://sebastianhanisch-mg1-kingman-demo.streamlit.app/) fragt, wie die Wartezeit von **Streuungszahlen** (ca², cs²) abhängt (Kingman, Allen-Cunneen). Hier gibt es keine Streuungszahl der Ankünfte (ca²) als Regler, sondern **Quellen mit Namen**; die Streuung der Bedienung steuert der Regler k (cs² = 1 / k). Allen-Cunneen erscheint nur als Näherung, deren Abstand zur Messung gezeigt wird.
* [`gate-demo`](https://sebastianhanisch-gate-demo.streamlit.app/) vergleicht Terminsystem und freie Anfahrt über **Stoßzeiten** und zeigt die Entscheidung. Hier ist die **Last stationär** und die Quelle abstrakt.
* Ein Modell mit zufälligen Pulks (Gruppenankünfte nach einem Poisson-Prozess, ein Bediener) steht bei Adan und Resing, *Queueing Systems*, Abschnitt 10.4; hier kommen die Pulks **pünktlich im Takt** (D^X/E_k/c). Gezeigt wird die Kurve über Pulkgröße und Last in diesem Modell; das Stück erzählt sie als „Zeigen mit Gegenprobe“, nicht als Entdeckung.

## Modell

* **Knoten:** c gleiche Bediener, eine Schlange, Reihenfolge der Ankunft (FIFO), unbegrenzter Warteraum, keine Blockierung. Bedienzeit Erlang-k mit Mittel 1 (k = 1 exponentiell, k = 16 fast fest); alle Zeiten in Bedienzeiten.
* **Last** ρ = Ankunftsrate / (c · Bedienrate); die Ankunftsrate ist λ = ρ · c je Bedienzeit und für alle drei Quellen gleich.
* **Quellen:** *Poisson* (exponentielle Zwischenankunftszeiten), *Einzelfahrplan* (ein Fahrzeug alle 1 / λ), *Pulk-Fahrplan* (m Fahrzeuge zugleich alle m / λ; m = 1 ist der Einzelfahrplan). Fahrpläne beginnen beim ersten Takt, ohne Verspätung.
* **Gemeinsame Zufallszahlen:** Bei gleichem Seed treffen alle drei Quellen auf dieselben Bedienzeiten.
* **Kennzahlen:** mittlere Wartezeit der Ankünfte 301 bis 6000 (die ersten 300 sind das Einschwingen) und deren 90-%-Quantil, gemittelt über die Seeds; Standardfehler = Standardabweichung der Seed-Mittel / Wurzel aus der Zahl der Seeds.
* **m\*:** kleinste Pulkgröße des Gitters {1, 2, 3, 4, 5, 6, 8, 10, 12, 16}, deren Wartezeit mindestens 2 Standardfehler über der von Poisson liegt (Standardfehler der Differenz = Wurzel aus der Summe der Quadrate beider Standardfehler).
* **Live-Lauf und vorgerechnete Tabelle (P1-E4):** Die App rechnet live mit 5 Seeds (Seed bis Seed + 4); die Tabelle `qak_tabelle.json` stammt aus 40 Seeds (14000 bis 14039, `tools/messreihe.py`). Beim Standard-Seed sind die 5 Live-Seeds die ersten 5 der 40.
* **Minuten:** Ein Regler legt die Bedienzeit in Minuten fest (ausgedachter Wert) und rechnet nur die Anzeige um.

Formeln und Symbole stehen im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

Der Knoten rechnet mit einer Freizeit je Bediener (`qak_algorithm.py`). Als **unabhängige Gegenprobe** läuft in den Tests eine zweite Simulation mit Ereignisliste und ausdrücklicher Schlange (`tests/oracle_ereignisliste.py`); sie liefert auf 400 Zufallsinstanzen (darunter Pulks und ganzzahlige Gleichstände) **bitgleiche** Wartezeiten.
Die hier benutzten exakten Formeln gelten nur für die Zufalls-Quelle: Erlang C (M/M/c), Pollaczek-Chintschin (c = 1, beliebige Erlang-k-Bedienung) und M/D/1. Allen-Cunneen (Wartezeit von M/M/c mal (ca² + cs²) / 2, ca² = Varianzzahl der Zwischenankunftszeiten: Poisson 1, Einzelfahrplan 0, Pulk m − 1) wird auf die Fahrpläne **mechanisch** angewandt und nur als Näherung mit Abstand gezeigt.
Der Zufall ist SplitMix64 (`qak_zufall.py`, unveränderte Kopie aus `kai-gesamt-demo`, Prüfsumme im Test), kein `numpy.random`.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen: c = 2, Erlang-2-Bedienung, **Mittel über 40 Seeds (14000 bis 14039)**, je 6000 Ankünfte (die ersten 300 nicht gewertet), mittlere Wartezeit in Bedienzeiten. Die Erwartung und die Schwellen standen **vor dem Lauf** in `tools/HYPOTHESEN.md`
(Vorwissen aus einer früheren Messreihe mit anderen Seeds war vorhanden, die Hypothesen sind also nicht blind); der vollständige Bericht steht in `tools/ERGEBNIS.md`. Standardfehler dieser Tabelle: höchstens 0,08 (Poisson bei ρ = 0,9), sonst höchstens 0,03.

| ρ | Poisson | Einzelfahrplan (m = 1) | Pulk m = 4 | Pulk m = 8 | Pulk m = 16 | m\* |
|---|---|---|---|---|---|---|
| 0,5 | 0,26 | 0,02 | 0,45 | 1,41 | 3,39 | 4 |
| 0,6 | 0,44 | 0,05 | 0,48 | 1,42 | 3,39 | 4 |
| 0,7 | 0,74 | 0,13 | 0,56 | 1,46 | 3,40 | 5 |
| 0,8 | 1,34 | 0,31 | 0,74 | 1,61 | 3,49 | 8 |
| 0,9 | 3,09 | 0,91 | 1,34 | 2,16 | 3,97 | 16 |

* Der Einzelfahrplan wartet bei ρ = 0,6, 0,8 und 0,9 jeweils weniger als die Hälfte der Poisson-Wartezeit (z. B. 0,31 gegen 1,34 bei ρ = 0,8). Test: `test_claims.py::test_haupttabelle_stimmt_mit_neuberechnung_und_readme`, `test_h1a_bis_h1f`.
* **m\* wächst mit der Last:** 4, 4, 5, 8, 16 bei ρ = 0,5 / 0,6 / 0,7 / 0,8 / 0,9. Der Pulk von 8 wartet bei ρ = 0,6 und 0,8 länger als Zufall, bei ρ = 0,9 kürzer (2,16 gegen 3,09). Die Wartezeit des Pulk-Fahrplans ist in m bei jedem der fünf ρ nicht fallend (jeder Schritt höchstens 2 Standardfehler unter dem Vorgänger).
* **Bedienstreuung (ρ = 0,8, c = 2):** m\* = 10, 8, 8, 8 bei Erlang-k-Bedienung mit k = 1, 2, 4, 16. **Bedienerzahl (ρ = 0,8, k = 2):** m\* = 8, 8, 10 bei c = 1, 2, 4. So lauten die Werte in dieser Messreihe; sie hängen an **knappen Gleichständen** zwischen Pulk und Poisson: bei k = 1 liegt der Pulk von 8 mit 1,87 gegen 1,80 (Differenz 0,07, weniger als 2 Standardfehler der Differenz = 0,09) knapp unter der Schwelle, bei c = 4 der Pulk von 8 mit 0,58 gegen 0,57 ebenso. Mit anderen Seeds gaben je 40 Seeds bei k = 1 den Wert 8 oder 10, bei k = 16 den Wert 6 oder 8 und bei c = 4 den Wert 8 oder 10; stationär (20 Seeds mit je 100000 Ankünften) kam 8, 8, 8, 6 bzw. 8, 8, 8 (diese Läufe stehen **nicht im Test**, sie stammen aus der unabhängigen Aussagenprüfung). Belegt ist deshalb nur: bei ρ = 0,8 liegt m\* für alle gemessenen k und c zwischen 6 und 10; der Einfluss von k und c ist kleiner als der Gitterschritt und mit 40 Seeds nicht sicher vom Zufall zu trennen. Test (nur die Zahlen dieser Messreihe und die beiden Gleichstände): `test_streuung_und_bedienerzahl`.
* **Allen-Cunneen als Näherung (c = 2, k = 2), Abstand = (Formel − Messung) / Messung:** Poisson −3,5 / −0,6 / +3,5 % bei ρ = 0,6 / 0,8 / 0,9 (Betrag höchstens 5 %); Einzelfahrplan +159,0 / +41,5 / +17,4 %; Pulk m = 8 +48,9 / +315,3 / +640,5 %. Die Näherung überschätzt also den Einzelfahrplan und den Pulk-Fahrplan mit m = 8 bei allen drei Lasten.
  Test: `test_allen_cunneen_abstaende`.
* **Gegenproben des Kerns (12 Proben, je 40 Seeds, 20000 Ankünfte):** M/M/1 und M/M/2 (Erlang C), M/E_k/1 für k = 2, 4, 16 (Pollaczek-Chintschin) und M/D/1, je bei ρ = 0,6 und 0,8 (M/D/1 bei 0,5 und 0,8): alle innerhalb 3 Standardfehler, der größte Abstand ist 1,9. Test: `test_gegenproben_des_kerns`.
* **Urteile gegen die vorab festgelegten Hypothesen:** 11 von 12 bestätigt, **eine widerlegt:** H-AC2 (der Abstand der Näherung beim Einzelfahrplan sollte bei allen drei Lasten über 25 % liegen; bei ρ = 0,9 sind es 17,4 %). H-K und H-C (m\* nicht wachsend in k, nicht fallend in c) sind nur in dieser Messreihe bestätigt, sie hängen an den Gleichständen oben. Test: `test_urteile`.

**Zahl → Test.** Alle Zahlen dieses Abschnitts rechnet `tests/test_claims.py` mit dem Kern nach (exakt bis auf Gleitkomma-Rundung) und liest sie in dieser README wieder; was dort nicht steht, ist als „nicht im Test“ gekennzeichnet.

## Draufsicht

Die App hat einen spielbaren Blick von oben auf den Knoten: links die Quelle, in der Mitte die Warteschlange, rechts die c Bediener, jedes Fahrzeug ein Punkt. Neben Poisson steht die gewählte Quelle (ist Poisson gewählt, der Pulk-Fahrplan), beide mit derselben mittleren Ankunftsrate und derselben Folge von Bedienzeiten (je Fahrzeugnummer); die Zahl der Ankünfte im Ausschnitt kann sich unterscheiden. Beim Pulk-Fahrplan kommen m Fahrzeuge im selben Tick an und stauen sich sichtbar auf; die Farbe eines wartenden Fahrzeugs zeigt seine bisherige Wartezeit. Zähler zeigen angekommen, gestartet, abgefertigt, die Schlange jetzt, die belegten Bediener, die mittlere Wartezeit der bisher Gestarteten und die längste Wartezeit der jetzt Wartenden. Bedienung: Abspielen und Pause, Einzelschritt, Neustart, Tempo, Zeitregler und Tastatur.

* **Die Draufsicht spielt den Lauf des Kerns ab und rechnet kein neues Modell.** Sie nimmt die Zeitstempel des Laufs (Ankunft, Start und Ende je Fahrzeug) und rundet sie auf Ticks zu einer Zehntel Bedienzeit; die Nummer des Bedieners leitet sie aus Start und Ende ab (der Kern führt keine Bedienernummer). Der Ausschnitt sind 300 Ticks ab dem Zeitpunkt, zu dem bei mittlerer Rate die 300. Ankunft fällig ist; die ersten Fahrzeuge darin können noch zu den 300 nicht gewerteten Ankünften zählen. Die Zähler und die mittlere Wartezeit gelten nur für diesen einen Ausschnitt (30 Bedienzeiten, ein Seed) und können weit von den Mittelwerten oben liegen: Beim Standard-Seed 14000 zeigt der Ausschnitt für Poisson 1,64 und für den Pulk-Fahrplan 1,48, die Tabelle oben dagegen Poisson 1,34 und Pulk 1,61. Die Rundung auf Zehntel Bedienzeiten ändert die mittlere Wartezeit des Ausschnitts nur um höchstens 0,013 (gemessen an 40 Seeds und den drei Quellen bei den Voreinstellungen); die Zähler ersetzen die Mittelwerte oben nicht. Test: `test_rundung_und_ausschnitt_der_draufsicht`.
* **Format und Regeln:** `ANIMATION.md` (Felder der Szene, Rundung, was die Seite zeigt). Der Szenenbau benutzt nur Ganzzahl- und Rundungsrechnung, die Szene ist daher bei gleichen Läufen praktisch auf jeder Plattform dieselbe (die Zeitstempel des Kerns kommen aus Gleitkommarechnung, deren letzte Stelle abweichen kann); eine Szene aus einem kurzen Lauf ist dieselbe wie die aus einem langen.
* **Tests:** `tests/test_szene.py` (Format, Determinismus, kurzer gegen langer Lauf, Zähler der Szene gegen eine unabhängige Zählung am Rohprotokoll, Handbeispiele, Randfälle, Rundungsabweichung und Standard-Seed-Beispiel des Ausschnitts, nur Ganzzahl- und Rundungsrechnung am Syntaxbaum) und `tests/test_draufsicht.py` mit `tests/draufsicht_pruefen.js` (Seite selbstgenügend, Datenblock einbettbar, Höhenmeldung, Skript mit Node gegen eine unabhängige Zählung und gegen ein nachgebautes `document`; ohne Node übersprungen, Einbindung in die App).
* **Voraussetzung:** Streamlit ab 1.64 (`st.iframe`). Wie alle Anlagenwerte sind die Reglerwerte angenommen.

## Ehrliche Grenzen

* **Ein Knoten, eine Umsetzung:** Die Zahlen gelten für diesen Knoten (c ≤ 4, Erlang-k-Bedienung, FIFO) und dieses Gitter; die kritische Pulkgröße ist keine Naturkonstante. Bei der Streuung der Bedienung und der Bedienerzahl ist nur ρ = 0,8 gemessen.
* **Live-Lauf mit 5 Seeds:** m\* im Live-Lauf kann um ein Gitterfeld von der Tabelle (40 Seeds) abweichen; bei hoher Last (ρ = 0,9) findet der Live-Lauf mit anderen Seeds in etwa einem Drittel der Fälle gar kein m\* im Gitter (13 von 40 Läufen mit je 5 anderen Seeds, aus der unabhängigen Aussagenprüfung, **nicht im Test**). Beim Standard-Seed lieferte der Live-Lauf in der Prüfung die Tabellenwerte (m\* = 8 bei der Voreinstellung, 4 bei ρ = 0,5, 16 bei ρ = 0,9).
* **Fahrpläne sind pünktlich, die Quelle ist unabhängig vom Knoten, es gibt eine Quelle:** die Nachfolger-Stücke heben je eine dieser Annahmen auf.
* **Allen-Cunneen mit ca²:** Die Form ist Gleichung (2.14) bei Whitt, *Approximations for the GI/G/m queue* (Production and Operations Management 2(2), 1993); er gibt an, dass Allen sie Allen-Cunneen-Näherung nennt. Sein Modell setzt unabhängige, gleich verteilte Zwischenankunftszeiten voraus; der Pulk-Fahrplan erfüllt das nicht. Whitt stellt an exakten Werten fest, dass sie die Wartezeit bei ca² < cs² eher überschätzt.
* **Aussagen gelten für das gemessene Gitter:** „m\* wächst mit ρ“ ist an fünf Lasten gemessen (ρ = 0,5 bis 0,9), nicht an jeder.
* **Deutungen:** Warum der Pulk wartet (m Fahrzeuge zugleich treffen auf c Bediener), ist hier eine Erklärung, keine Messung.
* **Literaturtests:** Erlang C und Pollaczek-Chintschin stehen bei Adan und Resing, *Queueing Systems* (Fassung vom 26.03.2015), Gleichungen (5.1), (5.3), (7.14) und (7.15), und auf den Seiten „Pollaczek–Khinchine formula“, „M/D/1 queue“ und „M/M/c queue“ der englischsprachigen Wikipedia (gelesen 2026-12-20; das dortige M/D/1-Zahlenbeispiel ist getestet). Die Allen-Cunneen-Form ist gegen Whitt (2.14) getestet, darunter ein Zahlenwert seines Aufsatzes.

## Verifikation

Insgesamt 196 Tests (`pytest --collect-only -q tests`).

* **Kern:** Handrechnung auf Mini-Instanzen (Einzelfahrplan alle 2: Mittel 0; Pulk 2 alle 4 bei c = 1: 0 und 1, Mittel 0,5, wie M/D/1 bei ρ = 0,5; Pulk 3 alle 6: 0, 1, 2, Mittel 1,0) in `tests/test_algorithm.py`; Randfälle in `tests/test_edge_cases.py`.
* **Orakel:** `tests/test_oracle_quellen_am_knoten.py` (Zweitsimulation bitgleich; Erlang C gegen die exakte Markow-Kette; Simulation gegen Markow-Kette, Pollaczek-Chintschin und M/D/1 innerhalb 3 Standardfehler).
* **Literatur und Eigenschaften:** `tests/test_literatur_quellen_am_knoten.py`, `tests/test_eigenschaften_quellen_am_knoten.py` (Wartezeit nie negativ, wächst je Lauf mit der Last, Skalierung der Zeiten, Einzelfahrplan wartet im Mittel weniger als Poisson, Pulkwartezeit wächst mit m, gleiche Seeds gleiche Ergebnisse, Zweig-Test).
* **Zufallskern:** unveränderte Kopie, Prüfsumme (`tests/test_zufall_kopie.py`).
* **Aussagen:** `tests/test_claims.py` (Zahlen dieser README), `tests/test_verdicts.py` (Schwellen und Zahlen der Verdikt-Texte), `tests/test_presets.py` (Aussage jedes Presets).
* **Draufsicht:** `tests/test_szene.py`, `tests/test_draufsicht.py` und `tests/draufsicht_pruefen.js` (siehe Abschnitt „Draufsicht“).
* **Oberfläche:** AppTest-Rauchtest, Layout (Schnellstart oben in der Seitenleiste, fester Kopf, aktives Preset hervorgehoben), Footer, Laufzeit-Importe.
* Die Tests laufen unter Windows und Linux; unter Windows kann ein Checkout mit CRLF-Zeilenenden die Kopie des Zufallskerns verändern, der Test normalisiert die Zeilenenden vor der Prüfsumme.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `ANIMATION.md` | Format der Szene der Draufsicht, Regeln |
| `app.py` | Streamlit-App |
| `qak_algorithm.py` | Kern: der Knoten (Freizeit je Bediener) und ein Lauf |
| `qak_constants.py` | Regler-Grenzen, Messaufbau, Farben, Presets |
| `qak_draufsicht.html` | Seite der Draufsicht (selbstgenügend: Datenblock, Kern, Bedienung) |
| `qak_evaluation.py` | Messungen, m\*, Allen-Cunneen-Tabelle, Verdikte |
| `qak_layout.py` | Fester Kopf (Stylesheet) |
| `qak_precomputed.py` | Lader der vorgerechneten Tabelle |
| `qak_presets.py` | Permalink, Presets, Zufalls-Seed-Button |
| `qak_scenario.py` | die drei Quellen und die Bedienzeiten |
| `qak_tabelle.json` | vorgerechnete Tabelle (40 Seeds), erzeugt von `tools/messreihe.py` |
| `qak_szene.py` | Szene der Draufsicht aus dem Protokoll eines Laufs, Einbettung in die Seite |
| `qak_theorie.py` | Erlang C, Pollaczek-Chintschin, M/D/1, Allen-Cunneen |
| `qak_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `qak_zufall.py` | SplitMix64 und ln, unveränderte Kopie aus `kai-gesamt-demo` |
| `tools/HYPOTHESEN.md`, `tools/ERGEBNIS.md`, `tools/messreihe.py` | Hypothesen vor dem Lauf, Bericht, Messskript |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt; Streamlit ab 1.64 für die Draufsicht) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `tests/` | Handrechnung, Randfälle, Orakel, Literatur, Eigenschaften, Claims, Verdikte, Presets, Layout, AppTest, Footer, Laufzeit-Importe, Szene und Draufsicht (mit `draufsicht_pruefen.js`) |

## Bewusst nicht umgesetzt

* **Gestaffelte Pulks** (Fahrzeuge eines Pulks mit Abstand): Alle m Fahrzeuge kommen zur selben Zeit (einfachste Form).
* **Verspätung, Rückstau auf die Quelle (Flotte), zwei Quellen:** eigene Stücke der Reihe.
* **Flotten-Läufe:** werden hier nicht gebraucht.
* **PDF-Export:** nicht vorgesehen.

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

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
