#!/usr/bin/env python3
"""
seminarkanon_graphml.py – erzeugt aus seminarkanon.json einen bipartiten Graphen
(Stimmzettel ↔ Werke) im GraphML-Format und reichert die Werkknoten mit Daten
aus seminarkanon.tsv an.

Aufruf (aus dem Wurzelverzeichnis des Repositoriums):
    python3 seminarkanon_graphml.py
oder mit expliziten Pfaden:
    python3 seminarkanon_graphml.py daten/seminarkanon.json daten/seminarkanon.tsv daten/seminarkanon.graphml
Ohne Argumente werden die Dateien im Ordner daten/ neben diesem Skript verwendet.

Regeln:
  * Knoten Typ "voter": ein Knoten pro Stimmzettel (ID "v<Nr.>",
    Label "Nr. 1 (Pseudonym)" bzw. "Nr. 24 (anonym)").
  * Knoten Typ "work": ein Knoten pro Wikidata-ID des Werks. Werkkomplexe
    werden zusammengefasst: Einzelbände und Gesamtreihe ergeben einen Knoten mit
    der Wikidata-ID des Komplexes. Label "Autor*in: Titel", z. B. "Anna Burns: Milkman".
  * Kanten: eine ungerichtete Kante pro Nennung auf Platz 1–10, Gewicht 1.
    Punkte und Ränge spielen keine Rolle; Titel jenseits von Platz 10 und leere
    Plätze werden ignoriert.

Anreicherung der Werkknoten aus der TSV (Zeile mit derselben Wikidata-ID):
  * language_category, publication_year (aus publication_year_edtf: das
    früheste genannte Jahr als ganze Zahl, z. B. "{1808,1832}" → 1808,
    "-0799/-0700" → -799, d. h. 800 v. Chr.), wikipedia_sitelinks, qrank, goodreads_ratings,
    goodreads_avg_rating, goodreads_reviews, librarything_members,
    librarything_avg_rating, librarything_reviews.
  * Leere Zellen werden weggelassen (in Gephi: kein Wert).
  * Hat ein Werkkomplex keine eigene Zeile (nur Einzelbände genannt), werden
    Sprache und frühestes Jahr aus den Einzelbänden übernommen; die
    Popularitätswerte bleiben leer, weil sie sich nicht sinnvoll addieren lassen.
  * Das Abrufdatum der Popularitätswerte steht als <desc> in den jeweiligen
    <key>-Definitionen und als Kommentar direkt nach dem öffnenden <graphml>-Tag.
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

WD = "http://www.wikidata.org/entity/"
DATA_DIR = Path(__file__).resolve().parent / "daten"
DEFAULT_PATHS = [DATA_DIR / "seminarkanon.json", DATA_DIR / "seminarkanon.tsv", DATA_DIR / "seminarkanon.graphml"]

# Spalte in der TSV → (Attributname im Graphen, Typ, Beschreibung)
TSV_FIELDS = [
    ("language_category", "language_category", str, "Originalsprache (normalisiert)"),
    ("publication_year_edtf", "publication_year", None, "Frühestes Erscheinungsjahr (astronomische Zählung wie in EDTF: -799 = 800 v. Chr.)"),
    ("novel_wikipedia_sitelinks", "wikipedia_sitelinks", int, "Anzahl der Wikipedia-Sprachversionen (Wikidata-Sitelinks)"),
    ("novel_qrank", "qrank", int, "QRank (Seitenaufrufe über alle Wikimedia-Projekte)"),
    ("novel_goodreads_ratings", "goodreads_ratings", int, "Goodreads: Anzahl der Bewertungen"),
    ("novel_goodreads_avg_rating", "goodreads_avg_rating", float, "Goodreads: Durchschnittsbewertung (1–5)"),
    ("novel_goodreads_reviews", "goodreads_reviews", int, "Goodreads: Anzahl der Rezensionen"),
    ("novel_librarything_members", "librarything_members", int, "LibraryThing: Anzahl der Mitglieder mit dem Werk"),
    ("novel_librarything_avg_rating", "librarything_avg_rating", float, "LibraryThing: Durchschnittsbewertung (1–5)"),
    ("novel_librarything_reviews", "librarything_reviews", int, "LibraryThing: Anzahl der Rezensionen"),
]
YEAR_RE = re.compile(r"-?\d{4}")


def most_common(values):
    return Counter(values).most_common(1)[0][0]


def earliest_year(edtf):
    """Frühestes Jahr aus einem EDTF-Ausdruck, z. B. '1844/1846', '{1605,1615}', '2019/..', '-0799/-0700'."""
    years = [int(y) for y in YEAR_RE.findall(edtf or "")]
    return min(years) if years else None


def load_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    by_qid = {r["novel_qid"]: r for r in rows if r.get("novel_qid")}
    # Abrufdatum je Popularitätsspalte (nur Datum, ohne Uhrzeit)
    retrieved = {}
    for col, *_ in TSV_FIELDS:
        dates = sorted({r[col + "_retrieved"][:10] for r in rows if r.get(col + "_retrieved") and r.get(col)})
        if dates:
            retrieved[col] = dates[0] if len(dates) == 1 else f"{dates[0]} bis {dates[-1]}"
    return by_qid, retrieved


def tsv_attributes(row):
    attrs = {}
    for col, name, typ, _ in TSV_FIELDS:
        val = (row.get(col) or "").strip()
        if not val:
            continue
        if col == "publication_year_edtf":
            year = earliest_year(val)
            if year is not None:
                attrs[name] = year
        else:
            attrs[name] = typ(val)
    return attrs


def build(data, tsv):
    G = nx.Graph()  # ohne Graph-Attribute: Gephi ignoriert sie ohnehin und warnt beim Import
    works = defaultdict(lambda: {"titles": [], "authors": [], "complex": None, "parts": set()})

    for b in data["ballots"]:
        vid = f"v{b['id']}"
        G.add_node(vid, type="voter", bipartite=0, ballot=b["id"],
                   label=f"Nr. {b['id']} ({'anonym' if b['voter_anonymous'] else b['voter']})")
        for w in b["works"]:            # nur Platz 1–10, overflow wird ignoriert
            if w["empty"]:
                continue
            cx = w["work_complex"]
            qid = cx["wikidata"] if cx else w["wikidata"]
            works[qid]["titles"].append(w["title"])
            works[qid]["authors"].append(", ".join(a["name"] for a in w["authors"]))
            works[qid]["parts"].add(w["wikidata"])
            if cx:
                works[qid]["complex"] = cx["label"]
            if G.has_edge(vid, qid):    # Sicherheitsnetz: zwei Teile desselben Komplexes
                print(f"Hinweis: Stimmzettel {b['id']} nennt {qid} mehrfach – eine Kante",
                      file=sys.stderr)
            G.add_edge(vid, qid, weight=1)

    for qid, info in works.items():
        author = most_common(info["authors"])
        title = info["complex"] or most_common(info["titles"])
        attrs = dict(type="work", bipartite=1,
                     label=f"{author}: {title}" if author else title,
                     title=title,
                     author=author,
                     wikidata=WD + qid,
                     work_complex=bool(info["complex"]))
        if qid in tsv:
            attrs.update(tsv_attributes(tsv[qid]))
        else:
            part_rows = [tsv[p] for p in info["parts"] if p in tsv]
            if part_rows:
                langs = {r["language_category"] for r in part_rows if r["language_category"]}
                if len(langs) == 1:
                    attrs["language_category"] = langs.pop()
                years = [y for y in (earliest_year(r["publication_year_edtf"]) for r in part_rows) if y is not None]
                if years:
                    attrs["publication_year"] = min(years)
                print(f"Hinweis: {qid} ({title}) fehlt in der TSV – Sprache und Jahr aus den "
                      f"Einzelbänden, keine Popularitätswerte", file=sys.stderr)
            else:
                print(f"Warnung: {qid} ({title}) fehlt in der TSV", file=sys.stderr)
        G.add_node(qid, **attrs)
    return G


def add_descriptions(xml, retrieved):
    """<desc> in die <key>-Definitionen der TSV-Attribute schreiben (GraphML-Standard)."""
    for col, name, _, text in TSV_FIELDS:
        desc = text
        if col in retrieved and col not in ("language_category", "publication_year_edtf"):
            desc += f"; abgerufen am {retrieved[col]}"
        desc = desc.replace("&", "&amp;").replace("<", "&lt;")
        xml = re.sub(rf'(<key id="[^"]+" for="node" attr.name="{name}" attr.type="[^"]+")\s*/>',
                     rf'\1>\n    <desc>{desc}</desc>\n  </key>', xml)
    return xml


def main():
    if len(sys.argv) == 1:
        json_path, tsv_path, out_path = DEFAULT_PATHS
    elif len(sys.argv) == 4:
        json_path, tsv_path, out_path = sys.argv[1:]
    else:
        sys.exit(__doc__)
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    tsv, retrieved = load_tsv(tsv_path)
    G = build(data, tsv)
    # GraphML-Booleans klein schreiben ("true"/"false"), wie es das Schema vorsieht
    xml = "\n".join(nx.generate_graphml(G, encoding="utf-8", prettyprint=True))
    xml = xml.replace(">True</data>", ">true</data>").replace(">False</data>", ">false</data>")
    xml = add_descriptions(xml, retrieved)
    pop_dates = sorted({d for c, d in retrieved.items() if c not in ("language_category", "publication_year_edtf")})
    comment = ("<!-- Seminarkanon 2026/2027: bipartites Netzwerk Stimmzettel – Werke. "
               f"Popularitätswerte (Wikipedia-Sitelinks, QRank, Goodreads, LibraryThing) abgerufen am "
               f"{', '.join(pop_dates)}. -->")
    with open(out_path, "w", encoding="utf-8") as f:
        # Kommentar erst nach dem öffnenden <graphml>-Tag: Gephi Lite erkennt GraphML nur,
        # wenn <graphml in der ersten oder zweiten Zeile steht.
        root, _, rest = xml.partition("\n")
        f.write("<?xml version='1.0' encoding='utf-8'?>\n" + root + "\n  " + comment + "\n" + rest + "\n")
    voters = sum(1 for _, d in G.nodes(data=True) if d["type"] == "voter")
    print(f"{voters} Stimmzettel, {G.number_of_nodes() - voters} Werke, "
          f"{G.number_of_edges()} Kanten → {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
