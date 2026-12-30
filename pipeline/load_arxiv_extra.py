"""Add arXiv cs.LG and cs.AI papers (not cross-listed in cs.CL) that look like language research.

Usage: python pipeline/load_arxiv_extra.py <duckdb file> <arxiv dir> [<arxiv dir> ...]

The directories hold pages from fetch_arxiv.py with the queries
cat:cs.LG ANDNOT cat:cs.CL and cat:cs.AI ANDNOT cat:cs.CL.
These categories are large and mostly not about language, so a paper is kept only if its title or
abstract (pre-filter, owner's rule Dec 30 2026)
  - names language models or NLP (language model, LLM, BERT, GPT, natural language, NLP, multilingual,
    speech recognition, machine translation, low-resource language, ...), or
  - names a language from LinguaMeta followed by language, text, speech, corpus, dataset or data.
Kept papers whose normalised title matches a paper already in `papers` are not added again.
Added papers get source 'arxiv' and booktitle 'arXiv preprint (<primary category>)'; their ids are in
table arxiv_extra (with the reason they passed the filter), so a rerun replaces exactly them.
"""
import json, re, sys, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
import duckdb

NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
WS = re.compile(r"\s+")
LM = re.compile(r"\b(language models?|large language|LLMs?|BERT|RoBERTa|GPT(-\d)?|ChatGPT|T5|LLaMA|Llama|Mistral|Qwen|"
                r"natural language|NLP|multilingual|cross-lingual|crosslingual|speech recognition|ASR|text-to-speech|"
                r"machine translation|low-resource languages?|tokeni[sz]er|word embeddings?|question answering|"
                r"text classification|sentiment analysis|named entity|summari[sz]ation|instruction[- ]tun\w*|"
                r"speech models?|spoken language)\b")


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def main(db, *dirs):
    con = duckdb.connect(db)
    names = [r[0] for r in con.execute(
        "select distinct name from dim_language where name is not null and length(name) >= 4 and speakers >= 100000").fetchall()]
    names = sorted({n for n in names if re.fullmatch(r"[A-Z][A-Za-z' -]+", n)}, key=len, reverse=True)
    LANG = re.compile(r"\b(" + "|".join(map(re.escape, names)) +
                      r")[- ](language|languages|text|texts|speech|corpus|corpora|dataset|datasets|data)\b")
    cache = Path(db).parent / "arxiv_extra_filtered.json"
    if cache.exists() and cache.stat().st_mtime > max(p.stat().st_mtime for d in dirs for p in Path(d).glob("*/DONE")):
        total, rows = json.loads(cache.read_text())
        dirs = ()
    else:
        rows, total = [], 0
    seen = set()
    for d in dirs:
        for f in sorted(Path(d).glob("*/page-*.xml")):
            for e in ET.parse(f).getroot().findall("a:entry", NS):
                aid = re.sub(r"v\d+$", "", e.findtext("a:id", namespaces=NS).rsplit("/abs/", 1)[-1])
                if aid in seen:
                    continue
                seen.add(aid); total += 1
                title = WS.sub(" ", e.findtext("a:title", namespaces=NS) or "").strip()
                abstract = WS.sub(" ", e.findtext("a:summary", namespaces=NS) or "").strip()
                text = f"{title} {abstract}"
                m = LM.search(text)
                why = f"lm:{m.group(0)}" if m else None
                if not why:
                    m = LANG.search(text)
                    why = f"language:{m.group(0)}" if m else None
                if not why:
                    continue
                pc = e.find("arxiv:primary_category", NS)
                pub = (e.findtext("a:published", namespaces=NS) or "")[:10]
                rows.append((aid, title, abstract, pub, pc.get("term") if pc is not None else None,
                             e.findtext("arxiv:doi", namespaces=NS), f"https://arxiv.org/abs/{aid}", norm_title(title), why))
    if dirs:
        cache.write_text(json.dumps([total, rows]))
    con.execute("""create or replace temp table ex (paper_id varchar, title varchar, abstract varchar, pub_date date,
                   primary_category varchar, doi varchar, url varchar, tn varchar, reason varchar)""")
    con.executemany("insert into ex values (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    old = con.sql("select count(*) from information_schema.tables where table_name = 'arxiv_extra'").fetchall()[0][0]
    if old:
        con.execute("delete from papers where paper_id in (select paper_id from arxiv_extra)")
    con.create_function("norm_title", norm_title, ["VARCHAR"], "VARCHAR")
    con.execute("""create or replace temp table have as select paper_id, norm_title(title) as tn from papers""")
    con.execute("""
        create or replace table arxiv_extra as
        select ex.*, h.paper_id as duplicate_of from ex
        left join have h on h.tn = ex.tn and length(ex.tn) >= 20
        where year(ex.pub_date) >= 2020
        qualify row_number() over (partition by ex.paper_id order by h.paper_id) = 1""")
    con.execute("""
        insert into papers by name
        select paper_id, 'arxiv' as source, title, abstract, year(pub_date) as year, null as month_raw,
               month(pub_date) as month, pub_date, 'arxiv_submission' as date_type, 'arxiv' as venues,
               'arXiv preprint (' || primary_category || ')' as booktitle, doi, url
        from arxiv_extra where duplicate_of is null and paper_id not in (select paper_id from papers)""")
    n = con.sql("""select count(*), count(*) filter (where duplicate_of is null),
                   count(*) filter (where reason like 'language:%') from arxiv_extra""").fetchall()[0]
    print(f"{total} cs.LG/cs.AI entries without cs.CL; {n[0]} pass the pre-filter "
          f"({n[2]} only by a language name); {n[1]} added, {n[0] - n[1]} already in the collection", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
