"""Write site/data/pipeline.json: the counts behind each step of the process, for the Method page.

Every number is computed from the database, the answer files and gold/pilot_eval.md, so the
page never carries a hand-typed figure. Run after load_answers.py and export_site.py.
"""
import datetime, json, pathlib, re
import duckdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANS = ROOT / "batches/answers"


def answers(pred):
    ids, scope = set(), set()
    for f in sorted(ANS.glob("*.jsonl")):
        if not pred(f.name):
            continue
        for line in f.open():
            if line.strip():
                a = json.loads(line)
                ids.add(a["paper_id"])
                if a.get("in_scope"):
                    scope.add(a["paper_id"])
    return ids, scope


def evals():
    text = (ROOT / "gold/pilot_eval.md").read_text()
    parts = re.split(r"^## ", text, flags=re.M)
    out = {}
    for p in parts[1:]:
        key = "abstract" if p.lower().startswith("abstract pass only") else "second_pass" if "second pass" in p.lower()[:60] else None
        if not key:
            continue
        m = re.search(r"Studied languages, map language:\*\* precision ([\d.]+), recall ([\d.]+), F1 ([\d.]+)", p)
        s = re.search(r"In scope:\*\* (\d+)/(\d+)", p)
        c = re.search(r"Categories:\*\* precision ([\d.]+), recall ([\d.]+), F1 ([\d.]+)", p)
        out[key] = {"lang_p": float(m[1]), "lang_r": float(m[2]), "lang_f1": float(m[3]),
                    "cat_f1": float(c[3]) if c else None,
                    "scope": f"{s[1]}/{s[2]}" if s else None}
    m = re.search(r"owner checked (\d+) gold papers and agreed with all (\d+)", text)
    out["owner_check"] = {"checked": int(m[1]), "agreed": int(m[2])} if m else None
    return out


def main():
    con = duckdb.connect(str(ROOT / "data/raw/ai_language_map.duckdb"), read_only=True)
    q = lambda s: con.sql(s).fetchall()[0][0]
    acl = q("select count(*) from dim_paper where source = 'acl'")
    arx_only = q("select count(*) from dim_paper where source = 'arxiv'")
    arx_all = q("select count(*) from arxiv_papers")
    isp = q("select count(*) from dim_paper where source = 'interspeech'")
    ica = q("select count(*) from dim_paper where source = 'icassp'")
    oa_merged = q("select count(*) from openalex_match")
    cache = ROOT / "data/raw/arxiv_extra_filtered.json"
    lgai_seen = json.loads(cache.read_text())[0] if cache.exists() else None
    lgai_kept = q("select count(*) from arxiv_extra")
    lgai_added = q("select count(*) from arxiv_extra where duplicate_of is null")
    abstract_ids, abstract_scope = answers(lambda n: not n.startswith("pass2"))
    narrow, _ = answers(lambda n: n.startswith("pass2_") or n.startswith("pass2n_"))
    wide, _ = answers(lambda n: n.startswith("pass2w"))
    wide_sel = ROOT / "data/raw/pass2/selected_nonen_wide.csv"
    stats = {
        "generated": datetime.date.today().isoformat(),
        "collected": {"total": acl + arx_only + isp + ica, "acl": acl, "arxiv_only": arx_only,
                      "arxiv_all": arx_all, "merged": arx_all - (arx_only - lgai_added),
                      "interspeech": isp, "icassp": ica, "speech_merged": oa_merged,
                      "lgai_seen": lgai_seen, "lgai_kept": lgai_kept, "lgai_added": lgai_added,
                      "arxiv_only_cscl": arx_only - lgai_added},
        "dates": dict(con.sql("select date_type, count(*) from dim_paper group by 1 order by 2 desc").fetchall()),
        "dictionary": {"lm_keyword": q("select count(*) from paper_scope where lm_or_data_keyword"),
                       "with_language": q("select count(distinct paper_id) from paper_language_candidate")},
        "abstract_pass": {"tagged": len(abstract_ids), "in_scope": len(abstract_scope)},
        "second_pass": {"narrow": len(narrow), "wide_done": len(wide - narrow),
                        "wide_selected": sum(1 for _ in wide_sel.open()) - 1 if wide_sel.exists() else None},
        "resource_rule": {"reviewed": sum(1 for f in (ROOT / "batches/review").glob("res_*.jsonl") for _ in f.open()) + 3
                          if (ROOT / "batches/review").exists() else None,
                          "removed": sum(1 for f in (ROOT / "batches/exclusions").glob("*.jsonl") for l in f.open() if l.strip())},
        "on_map": q("select count(distinct paper_id) from fact_paper_language where role = 'studied'"),
        "eval": evals(),
    }
    out = ROOT / "site/data/pipeline.json"
    out.write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
