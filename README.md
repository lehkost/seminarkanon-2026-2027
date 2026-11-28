# Seminarkanon 2026/2027

Top-10-Romanlisten aus dem Seminar 16480 „Die besten Bücher aller Zeiten? Kanonbildung im 21. Jahrhundert“ (FU Berlin, WiSe 2026/2027, Prof. Dr. Frank Fischer).

**Website:** https://lehkost.github.io/seminarkanon-2026-2027/

## Daten

[`daten/seminarkanon.json`](daten/seminarkanon.json) enthält alle 40 Stimmzettel (Namen pseudonymisiert) mit Wikidata-IDs für Werke und Autor\*innen. Die Daten wurden händisch erfasst, angereichert und überprüft.

[`daten/seminarkanon.tsv`](daten/seminarkanon.tsv) ergänzt die JSON-Datei um eine Zeile pro genanntem Werk mit Metadaten aus Wikidata und Popularitätswerten (Wikipedia-Sitelinks, QRank, Goodreads, LibraryThing), jeweils mit Abrufzeitpunkt.

[`daten/seminarkanon.graphml`](daten/seminarkanon.graphml) ist ein bipartites Netzwerk aus Stimmzetteln und Werken (erzeugt mit `python3 seminarkanon_graphml.py` im Wurzelverzeichnis aus JSON und TSV); die Werkknoten enthalten Originalsprache, frühestes Erscheinungsjahr und die Popularitätswerte aus der TSV.

## Notebook

[`notebooks/seminarkanon-analysen.ipynb`](notebooks/seminarkanon-analysen.ipynb) wertet JSON und TSV aus: Übereinstimmungen zwischen Stimmzetteln (mit und ohne Zusammenlegung von Werkkomplexen), Verteilung über die Originalsprachen (nach Werken und nach Nennungen), nicht-englischsprachige Werke pro Stimmzettel, die Verteilung der Werke nach Erscheinungsjahr, Goodreads und LibraryThing im Vergleich, das Geschlecht der Autor\*innen, Wikipedia-Sitelinks und QRank, die Frage, ob Werke von Autorinnen bei vergleichbarer Leserpopularität weniger enzyklopädische Anerkennung erhalten, einen Vergleich mit den beiden Top-100-Listen des Guardian (2026) sowie eine Netzwerkanalyse (interaktive Visualisierung, Degree, Betweenness Centrality).

[In Binder öffnen](https://mybinder.org/v2/gh/lehkost/seminarkanon-2026-2027/main?urlpath=lab/tree/notebooks/seminarkanon-analysen.ipynb) · [In Colab öffnen](https://colab.research.google.com/github/lehkost/seminarkanon-2026-2027/blob/main/notebooks/seminarkanon-analysen.ipynb)

## Entstehung

Die Website (`index.html`), das Notebook und die Skripte zur Umwandlung der Listen in JSON und zur Erzeugung der GraphML wurden mit Unterstützung von Claude (`claude-opus-5-5`) erstellt. Alle Ergebnisse wurden händisch geprüft und korrigiert.

### Herkunft der Popularitätswerte

Die Werte von Goodreads und LibraryThing wurden nicht automatisiert abgerufen. Die Werkseiten (281 Werke mit Goodreads-ID, 277 mit LibraryThing-ID) wurden am 28. November 2026 einzeln im Browser aufgerufen und lokal gespeichert. Das Speichern und Auswerten der Seiten erfolgte als Text und Data Mining für Zwecke der wissenschaftlichen Forschung (§ 60d i. V. m. § 87c Abs. 1 Nr. 5 UrhG); die gespeicherten Seiten selbst werden nicht veröffentlicht. Übernommen wurden ausschließlich einzelne aggregierte Kennzahlen, keine Rezensionstexte oder Nutzerdaten. Diese Kennzahlen sind als Fakten nicht urheberrechtlich geschützt und bilden nach Art und Umfang einen unwesentlichen Teil der jeweiligen Datenbank (§ 87b Abs. 1 UrhG). Wikipedia-Sitelinks stammen aus der Wikidata-API, QRank aus dem öffentlichen [QRank-Datensatz](https://qrank.wmcloud.org/).

## Lizenz

Die Daten im Ordner [`daten`](daten/) werden unter [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.de) veröffentlicht. Der Verzicht bezieht sich auf die Rechte der Herausgebenden an der Zusammenstellung; die Kennzahlen von Goodreads und LibraryThing stammen von den jeweiligen Plattformen (Abrufdatum siehe `_retrieved`-Spalten).

## Credits

[Frank Fischer](https://orcid.org/0000-0003-2419-6629) (Idee, Website, Auswertung), [Ashley Lau](https://orcid.org/0009-0002-9499-3981) (Anreicherung der Daten, Auswertung). Die Anreicherung erfolgte mit [OpenRefine](https://openrefine.org/) 3.10.0, die Website wurde mit Unterstützung von Claude Opus 5.5 erstellt.
