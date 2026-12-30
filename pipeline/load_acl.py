"""Load ACL Anthology papers (2020+) from the Anthology's XML into DuckDB.

Usage: python pipeline/load_acl.py <path to acl-anthology clone> <duckdb file> [--min-year 2020]

The XML lives in data/xml/ of https://github.com/acl-org/acl-anthology.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import duckdb

WS = re.compile(r"\s+")
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def month_number(raw):
    """First month named in a free-text month field ("May 31--2 June" -> 5, "6" -> 6)."""
    if not raw:
        return None
    raw = raw.strip().lower()
    if raw.isdigit() and 1 <= int(raw) <= 12:
        return int(raw)
    hits = [(raw.find(m), i + 1) for i, m in enumerate(MONTHS) if m in raw]
    return min(hits)[1] if hits else None


def text_of(el):
    if el is None:
        return None
    return WS.sub(" ", "".join(el.itertext())).strip() or None


def parse_collection(path: Path, min_year: int):
    root = ET.parse(path).getroot()
    coll_id = root.get("id")
    for vol in root.iter("volume"):
        meta = vol.find("meta")
        year = int(meta.findtext("year")) if meta is not None and meta.findtext("year") else None
        if year is None or year < min_year:
            continue
        month = meta.findtext("month")
        ingest = vol.get("ingest-date")
        venues = [v.text for v in meta.findall("venue") if v.text]
        booktitle = text_of(meta.find("booktitle"))
        vol_id = f"{coll_id}-{vol.get('id')}"
        for p in vol.findall("paper"):
            if p.get("type") == "frontmatter" or p.get("id") == "0":
                continue
            pid = f"{vol_id}.{p.get('id')}"
            # pub_date is never empty. Order of preference (see docs/methodology.md):
            # 1. month of the proceedings/issue as the Anthology records it -> first day of that month
            # 2. the date the volume was published in the Anthology, if it falls in the same year
            # 3. (later stages) a date stated in the paper itself or the event dates
            # 4. year only -> 1 January of that year, flagged so charts can treat it separately
            m = month_number(month)
            if m:
                pub_date, date_type = f"{year}-{m:02d}-01", "proceedings_month"
            elif ingest and ingest[:4] == str(year):
                m, pub_date, date_type = int(ingest[5:7]), ingest, "anthology_publication"
            else:
                pub_date, date_type = f"{year}-01-01", "year_only"
            yield {
                "paper_id": pid,
                "source": "acl",
                "title": text_of(p.find("title")),
                "abstract": text_of(p.find("abstract")),
                "year": year,
                "month_raw": month,
                "month": m,
                "pub_date": pub_date,
                "date_type": date_type,
                "venues": ",".join(venues),
                "booktitle": booktitle,
                "doi": p.findtext("doi"),
                "url": f"https://aclanthology.org/{pid}/",
            }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("anthology_dir")
    ap.add_argument("db")
    ap.add_argument("--min-year", type=int, default=2020)
    a = ap.parse_args()
    xml_dir = Path(a.anthology_dir) / "data" / "xml"
    files = sorted(f for f in xml_dir.glob("*.xml") if re.match(r"^\d{4}\.", f.name) and int(f.name[:4]) >= a.min_year)
    rows = []
    for f in files:
        rows.extend(parse_collection(f, a.min_year))
    con = duckdb.connect(a.db)
    con.execute("""
        create or replace table papers (
            paper_id varchar primary key, source varchar, title varchar, abstract varchar,
            year integer, month_raw varchar, month integer, pub_date date, date_type varchar, venues varchar, booktitle varchar, doi varchar, url varchar)
    """)
    con.executemany(
        "insert into papers values (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [tuple(r.values()) for r in rows],
    )
    n, n_abs, n_month = con.execute("select count(*), count(abstract), count(month) from papers").fetchone()
    print(f"{len(files)} collections, {n} papers, {n_abs} with abstracts, {n_month} with a month", file=sys.stderr)


if __name__ == "__main__":
    main()
