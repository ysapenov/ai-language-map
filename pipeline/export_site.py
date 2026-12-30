"""Export the data the static site reads (site/data/).

For each paper the languages come from Claude labels (fact_paper_language) when the paper
has them, otherwise from the dictionary pass (paper_language_candidate, papers with a
language-model or dataset keyword only). Until the full Claude run (stage 5) is done the
site is a draft: most counts come from the dictionary and have no categories.

Writes:
  site/data/countries.geojson  country shapes (Natural Earth 1:50m, public domain), props iso, name
  site/data/summary.json       per country: language, papers, categories, latest month, filter counts
  site/data/language/xx.json   per language with papers: papers newest first, monthly counts
                               (countries with the same state language share one file)
  site/data/languages.json     the languages table: name, ISO 639-3, family, speakers, papers, categories

Usage: python pipeline/export_site.py [path to ne_50m_admin_0_countries.geojson]
"""
import csv, json, sys, pathlib, collections, datetime
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "site/data"
NE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
CATS = ["pretraining_adaptation", "task_finetuning", "evaluation", "dataset_benchmark", "analysis", "survey_other"]


def shapes(src):
    if src is None:
        import urllib.request
        raw = urllib.request.urlopen(NE_URL, timeout=120).read()
    else:
        raw = open(src, "rb").read()
    gj = json.loads(raw)

    def rnd(c):
        return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 2), round(c[1], 2)]

    feats = []
    for f in gj["features"]:
        p = f["properties"]
        iso = p.get("ISO_A2_EH")
        if not iso or iso == "-99":
            continue
        g = f["geometry"]
        feats.append({"type": "Feature", "properties": {"iso": iso, "name": p["NAME"]},
                      "geometry": {"type": g["type"], "coordinates": rnd(g["coordinates"])}})
    (OUT / "countries.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                                      separators=(",", ":")))
    return len(feats)


def main(ne=None):
    OUT.mkdir(parents=True, exist_ok=True)
    for old in (OUT / "language").glob("*.json") if (OUT / "language").exists() else []:
        old.unlink()
    (OUT / "language").mkdir(exist_ok=True)
    n_shapes = shapes(ne)
    con = duckdb.connect(str(ROOT / "data/raw/ai_language_map.duckdb"), read_only=True)
    con.execute("""
      create temp view lang_map as
      select code, coalesce(map_language, code) as map_lang from dim_language;
      create temp view labelled as select paper_id from fact_paper_language union select paper_id from claude_tagged;
      create temp view pl as
        select f.paper_id, m.map_lang, list(distinct f.category) as cats, 'claude' as src
        from fact_paper_language f join lang_map m on m.code = f.language
        where f.role = 'studied' group by 1, 2
        union all
        select c.paper_id, m.map_lang, []::varchar[] as cats, 'dictionary' as src
        from paper_language_candidate c join lang_map m on m.code = c.language
        join paper_scope s on s.paper_id = c.paper_id and s.lm_or_data_keyword
        where c.paper_id not in (select paper_id from labelled)
        group by 1, 2;
      create temp view nlang as select paper_id, count(*) as n from pl group by 1;
    """)
    # generative flag only exists for Claude-labelled papers
    gen = {}
    ans = sorted((ROOT / "batches/answers").glob("*.jsonl"))
    for f in [a for a in ans if not a.name.startswith("pass2")] + [a for a in ans if a.name.startswith("pass2")]:
        for line in open(f):
            a = json.loads(line)
            gen[a["paper_id"]] = bool(a.get("generative_llm"))
    countries = con.execute("""
      select c.country, c.country_name, c.state_language, c.language_name, coalesce(m.map_lang, c.state_language)
      from dim_country c left join lang_map m on m.code = c.state_language""").fetchall()
    rows = con.execute("""
      select pl.map_lang, p.paper_id, p.title, p.pub_date, p.date_type, p.url, p.venues, p.booktitle,
             p.source, pl.cats, pl.src, n.n
      from pl join dim_paper p using (paper_id) join nlang n using (paper_id)""").fetchall()
    # estimated speakers per map language (LinguaMeta), for the "per million speakers" map
    speakers = dict(con.execute("select code, speakers from dim_language where speakers is not null").fetchall())
    by_lang = collections.defaultdict(list)
    for r in rows:
        by_lang[r[0]].append(r[1:])
    # key figures for the KPI row, one set per filter combination
    corpus = con.execute("select count(*), min(pub_date), max(pub_date) from dim_paper").fetchone()
    per_paper = {}
    for r in rows:
        d = per_paper.setdefault(r[1], {"langs": set(), "gen": gen.get(r[1]), "n": r[11]})
        d["langs"].add(r[0])
    lang_name = dict(con.execute("select coalesce(map_language, code), first(name order by speakers desc nulls last) from dim_language group by 1").fetchall())
    # compact per-paper index for the category slicer: the browser recounts papers per
    # language for any mix of categories and filters (mask 0 = no categories, dictionary only)
    pcats = collections.defaultdict(set)
    for r in rows:
        pcats[r[1]].update(r[9])
    lang_codes = sorted({l for d in per_paper.values() for l in d["langs"]})
    li = {l: i for i, l in enumerate(lang_codes)}
    (OUT / "papers_index.json").write_text(json.dumps({
        "cats": CATS, "langs": [[l, lang_name.get(l, l)] for l in lang_codes],
        "papers": [[sum(1 << CATS.index(c) for c in pcats[pid] if c in CATS), 1 if d["gen"] else 0, d["n"],
                    sorted(li[l] for l in d["langs"])] for pid, d in sorted(per_paper.items())]},
        ensure_ascii=False, separators=(",", ":")))
    kpis = {}
    for key, g, few in (("all", False, False), ("gen", True, False), ("few", False, True), ("gen_few", True, True)):
        pp = [d for d in per_paper.values() if (not g or d["gen"]) and (not few or d["n"] <= 5)]
        lc = collections.Counter(l for d in pp for l in d["langs"])
        top10 = {l for l, _ in lc.most_common(10)}
        outside = sum(1 for d in pp if d["langs"] - top10)
        kpis[key] = {"papers_used": len(pp), "languages": len(lc),
                     "outside_top10_share": round(outside / len(pp), 3) if pp else 0,
                     "top10": [lang_name.get(l, l) for l, _ in lc.most_common(10)]}
    summary = {"generated": datetime.date.today().isoformat(),
               "status": "draft",
               "note": "Draft: papers on languages other than English are tagged by Claude; papers only on "
                       "English still come from a dictionary pass and are under-counted.",
               "corpus": {"papers": corpus[0], "from": str(corpus[1])[:7], "to": str(corpus[2])[:7]},
               "kpis": kpis,
               "categories": CATS, "countries": {}}
    for iso, cname, lang, lname, mlang in countries:
        papers = sorted(by_lang.get(mlang, []), key=lambda r: (str(r[2]), r[0]), reverse=True)
        cats = collections.Counter(c for r in papers for c in r[8])
        months = collections.Counter(str(r[2])[:7] for r in papers if r[3] != "year_only")
        filt = lambda g, few: sum(1 for r in papers if (not g or gen.get(r[0])) and (not few or r[10] <= 5))
        summary["countries"][iso] = {
            "name": cname, "language": lname, "language_code": mlang, "papers": len(papers),
            "speakers": speakers.get(mlang),
            "categories": {c: cats.get(c, 0) for c in CATS},
            "categorised": sum(1 for r in papers if r[9] == "claude"),
            "latest_month": max(months) if months else None,
            "filtered": {"gen": filt(True, False), "few": filt(False, True), "gen_few": filt(True, True)}}
    # one paper list per language with papers (map languages and all others), and the languages table
    fam = {}
    gl = ROOT / "data/raw/glottolog/languages.csv"
    if gl.exists():
        fam = {r["ID"]: r["Name"] for r in csv.DictReader(gl.open()) if r["Level"] == "family"}
    meta = {r[0]: r[1:] for r in con.execute(
        "select code, iso639_3, family_glottocode, macroarea from dim_language").fetchall()}
    member_fam = dict(con.execute("""select coalesce(map_language, code), first(family_glottocode order by speakers desc nulls last)
                                     from dim_language where family_glottocode is not null group by 1""").fetchall())
    own_name = dict(con.execute("select code, name from dim_language").fetchall())
    on_map = collections.defaultdict(list)
    for iso, cname, lang, lname, mlang in countries:
        on_map[mlang].append(iso)
    table = []
    for mlang, papers in by_lang.items():
        papers = sorted(papers, key=lambda r: (str(r[2]), r[0]), reverse=True)
        name = own_name.get(mlang) or lang_name.get(mlang, mlang)
        months = collections.Counter(str(r[2])[:7] for r in papers if r[3] != "year_only")
        (OUT / "language" / f"{mlang}.json").write_text(json.dumps({
            "language_code": mlang, "language": name,
            "monthly": dict(sorted(months.items())),
            "year_only": sum(1 for r in papers if r[3] == "year_only"),
            "papers": [{"id": r[0], "title": r[1], "date": str(r[2]), "date_type": r[3], "url": r[4],
                        "venue": (r[6] or r[5] or ("arXiv" if r[7] == "arxiv" else "")),
                        "categories": r[8], "source": r[9], "n_languages": r[10],
                        "generative": gen.get(r[0])} for r in papers]},
            ensure_ascii=False, separators=(",", ":")))
        iso3, famcode, area = meta.get(mlang, (None, None, None))
        famcode = famcode or member_fam.get(mlang)
        cats = collections.Counter(c for r in papers for c in r[8])
        table.append({"code": mlang, "name": name, "iso639_3": iso3 or (mlang if len(mlang) == 3 else None),
                      "family": fam.get(famcode) if famcode else None, "area": area,
                      "speakers": speakers.get(mlang), "papers": len(papers),
                      "tagged": sum(1 for r in papers if r[9] == "claude"),
                      "generative": sum(1 for r in papers if gen.get(r[0])),
                      "categories": {c: cats.get(c, 0) for c in CATS},
                      "latest_month": max(months) if months else None,
                      "countries": sorted(on_map.get(mlang, []))})
    table.sort(key=lambda d: -d["papers"])
    (OUT / "languages.json").write_text(json.dumps({"generated": datetime.date.today().isoformat(),
                                                   "languages": table}, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(table)} languages with papers")
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    have = sum(1 for v in summary["countries"].values() if v["papers"])
    print(f"{n_shapes} shapes; {have} of {len(countries)} countries have papers")


if __name__ == "__main__":
    main(*sys.argv[1:2])
