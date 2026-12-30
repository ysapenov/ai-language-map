"""Load the downloaded arXiv pages into DuckDB and merge them with the ACL papers.

Usage: python pipeline/load_arxiv.py <arxiv dir> <duckdb file>

- arxiv_papers: every cs.CL entry (id, title, abstract, first submission date, categories, DOI, journal ref)
- arxiv_acl_match: arXiv preprints that are the same paper as an ACL Anthology paper
  (same normalised title, ACL paper not older than one year before the preprint)
- papers: arXiv entries with no ACL match are added with source = 'arxiv',
  pub_date = first submission date and date_type = 'arxiv_submission'.
  Matched preprints are not added again; the ACL record stays the paper of record.
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import duckdb

NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
WS = re.compile(r"\s+")


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def main(adir, db):
    rows = {}
    for f in sorted(Path(adir).glob("*/page-*.xml")):
        root = ET.parse(f).getroot()
        for e in root.findall("a:entry", NS):
            aid = e.findtext("a:id", namespaces=NS).rsplit("/abs/", 1)[-1]
            base = re.sub(r"v\d+$", "", aid)
            title = WS.sub(" ", e.findtext("a:title", namespaces=NS) or "").strip()
            rows[base] = (
                base,
                title,
                WS.sub(" ", e.findtext("a:summary", namespaces=NS) or "").strip(),
                (e.findtext("a:published", namespaces=NS) or "")[:10],
                e.find("arxiv:primary_category", NS).get("term") if e.find("arxiv:primary_category", NS) is not None else None,
                " ".join(c.get("term") for c in e.findall("a:category", NS)),
                e.findtext("arxiv:doi", namespaces=NS),
                e.findtext("arxiv:journal_ref", namespaces=NS),
                f"https://arxiv.org/abs/{base}",
                norm_title(title),
            )
    con = duckdb.connect(db)
    con.execute("""create or replace table arxiv_papers (
        arxiv_id varchar primary key, title varchar, abstract varchar, published date, primary_category varchar,
        categories varchar, doi varchar, journal_ref varchar, url varchar, title_norm varchar)""")
    import csv  # noqa: E402  (kept local: only used for the temporary file)
    tmpcsv = Path(db).parent / "arxiv_papers.csv"
    with open(tmpcsv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["arxiv_id", "title", "abstract", "published", "primary_category", "categories", "doi", "journal_ref", "url", "title_norm"])
        w.writerows(rows.values())
    con.execute(f"insert into arxiv_papers select * from read_csv('{tmpcsv}', header=true, types={{'published':'DATE'}}, all_varchar=false)")

    # Match preprints to ACL papers by normalised title (ignore very short titles)
    con.create_function("norm_title", norm_title, ["VARCHAR"], "VARCHAR")
    con.execute("""
        create or replace table arxiv_acl_match as
        with acl as (select paper_id, norm_title(title) as tn, pub_date from papers where source = 'acl')
        select a.arxiv_id, acl.paper_id
        from arxiv_papers a join acl on a.title_norm = acl.tn
        where length(a.title_norm) >= 20 and acl.pub_date >= a.published - interval 1 year
        qualify row_number() over (partition by a.arxiv_id order by acl.pub_date) = 1
    """)
    con.execute("delete from papers where source = 'arxiv'")
    con.execute("""
        insert into papers by name
        select arxiv_id as paper_id, 'arxiv' as source, title, abstract,
               year(published) as year, null as month_raw, month(published) as month,
               published as pub_date, 'arxiv_submission' as date_type,
               'arxiv' as venues, 'arXiv preprint (' || primary_category || ')' as booktitle, doi, url
        from arxiv_papers
        where arxiv_id not in (select arxiv_id from arxiv_acl_match) and year(published) >= 2020
    """)
    n = con.execute("select (select count(*) from arxiv_papers), (select count(*) from arxiv_acl_match), (select count(*) from papers where source='arxiv')").fetchone()
    print(f"{n[0]} arXiv entries, {n[1]} matched to ACL papers, {n[2]} added as arXiv-only papers", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
