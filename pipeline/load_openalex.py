"""Add Interspeech and ICASSP papers (from fetch_openalex.py) to the papers table.

Usage: python pipeline/load_openalex.py <openalex dir> <duckdb file>

- Only conference papers with a title, from 2020 on.
- A paper whose normalised title (20+ characters) matches an ACL Anthology or arXiv paper already in
  `papers` is not added again; the existing record stays the paper of record (table openalex_match).
- paper_id is the OpenAlex work id (W...), source 'interspeech' or 'icassp',
  pub_date the OpenAlex publication date (the conference or proceedings date), date_type 'conference_publication'.
"""
import json, re, sys, unicodedata
from pathlib import Path
import duckdb

VENUE = {"interspeech": "Interspeech", "icassp": "ICASSP"}


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def main(odir, db):
    rows = []
    for name, venue in VENUE.items():
        for line in open(Path(odir) / f"{name}.jsonl", encoding="utf-8"):
            w = json.loads(line)
            if w["type"] != "conference-paper" or not w["title"] or not w["date"] or w["date"] < "2020-01-01":
                continue
            rows.append((w["id"], name, w["title"].strip(), w["abstract"], w["date"], venue,
                         f"{venue} {w['date'][:4]}", (w["doi"] or "").replace("https://doi.org/", "") or None,
                         w["url"] or w["doi"], norm_title(w["title"])))
    con = duckdb.connect(db)
    con.execute("""create or replace temp table oa (paper_id varchar, source varchar, title varchar, abstract varchar,
                   pub_date date, venues varchar, booktitle varchar, doi varchar, url varchar, tn varchar)""")
    con.executemany("insert into oa values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    con.create_function("norm_title", norm_title, ["VARCHAR"], "VARCHAR")
    con.execute("""
        create or replace table openalex_match as
        with p as (select paper_id, norm_title(title) as tn from papers where source in ('acl', 'arxiv'))
        select oa.paper_id as openalex_id, oa.source, p.paper_id
        from oa join p using (tn) where length(oa.tn) >= 20
        qualify row_number() over (partition by oa.paper_id order by p.paper_id) = 1""")
    con.execute("delete from papers where source in ('interspeech', 'icassp')")
    con.execute("""
        insert into papers by name
        select paper_id, source, title, abstract, year(pub_date) as year, null as month_raw, month(pub_date) as month,
               pub_date, 'conference_publication' as date_type, venues, booktitle, doi, url
        from oa where paper_id not in (select openalex_id from openalex_match)
        qualify row_number() over (partition by tn order by paper_id) = 1""")
    n = con.execute("""select (select count(*) from oa), (select count(*) from openalex_match),
                              (select count(*) from papers where source in ('interspeech', 'icassp'))""").fetchone()
    print(f"{n[0]} Interspeech/ICASSP papers, {n[1]} already in the collection, {n[2]} added", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
