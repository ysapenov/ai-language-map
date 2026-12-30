"""Draw the stratified gold sample (100 papers) for stage 3.

Usage: python pipeline/sample_gold.py <duckdb file> <out csv>

Strata (by the dictionary pass and the keyword flag):
  high_resource  30  LM/dataset keyword; 1-2 candidate languages, all with >= 50M speakers
  low_resource   30  LM/dataset keyword; at least one candidate language with < 50M speakers, <= 2 languages
  multilingual   15  LM/dataset keyword; 3 or more candidate languages
  no_language    15  LM/dataset keyword; no candidate language
  out_of_scope   10  no LM/dataset keyword
Within each stratum: about half ACL, half arXiv; fixed seed so the sample can be rebuilt.
"""
import sys

import duckdb

STRATA = {"high_resource": 30, "low_resource": 30, "multilingual": 15, "no_language": 15, "out_of_scope": 10}


def main(db, out):
    con = duckdb.connect(db)
    con.execute("select setseed(0.29)")
    con.execute("""
        create or replace temp table s as
        with c as (
            select c.paper_id, count(distinct l.map_language) n_lang,
                   min(coalesce(l.speakers, 0)) min_speakers
            from paper_language_candidate c join dim_language l on l.code = c.language
            group by 1)
        select p.paper_id, p.source, p.title, p.url, p.pub_date,
               case
                 when not sc.lm_or_data_keyword then 'out_of_scope'
                 when c.paper_id is null then 'no_language'
                 when c.n_lang >= 3 then 'multilingual'
                 when c.min_speakers >= 50000000 then 'high_resource'
                 else 'low_resource' end as stratum
        from papers p join paper_scope sc using (paper_id) left join c using (paper_id)
        where p.abstract is not null
    """)
    parts = []
    for name, n in STRATA.items():
        for src, k in (("acl", n - n // 2), ("arxiv", n // 2)):
            parts.append(f"(select * from s where stratum = '{name}' and source = '{src}' order by random() limit {k})")
    con.execute(f"copy ({' union all '.join(parts)} order by stratum, paper_id) to '{out}' (header)")
    print(con.execute(f"select stratum, source, count(*) from read_csv('{out}') group by all order by 1,2").fetchall(), file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
