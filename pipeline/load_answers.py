"""Load Claude tagging answers (batches/answers/*.jsonl) into fact_paper_language.

One row per paper x studied language x category, label_source 'claude'.
Answers are validated against the batch they answer; ISO 639-3 codes are
mapped to dim_language codes. Out-of-scope papers and papers with no studied
language load nothing. Re-running replaces rows of the same batch.

Usage: python pipeline/load_answers.py [batches/answers/pilot_0001.jsonl ...]
"""
import glob, json, sys, pathlib
import duckdb
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = ROOT / "data/raw/ai_language_map.duckdb"
CATS = {"pretraining_adaptation", "task_finetuning", "evaluation",
        "dataset_benchmark", "analysis", "survey_other"}
ROLES = {"studied", "mentioned"}


def code_map(con):
    """ISO 639-3 (or LinguaMeta code) -> dim_language.code."""
    m = {}
    for code, iso in con.execute("select code, iso639_3 from dim_language").fetchall():
        m.setdefault(code, code)
        if iso and (iso not in m or len(code) < len(m[iso])):
            m[iso] = code
    return m


def validate(ans, batch_ids, path):
    errs = []
    ids = [a.get("paper_id") for a in ans]
    if ids != batch_ids:
        errs.append(f"{path}: paper_id order/count differs from the batch")
    for a in ans:
        pid = a.get("paper_id")
        for k in ("in_scope", "languages", "categories", "generative_llm", "confidence"):
            if k not in a:
                errs.append(f"{pid}: missing {k}")
        for c in a.get("categories", []):
            if c not in CATS:
                errs.append(f"{pid}: bad category {c}")
        for l in a.get("languages", []):
            if l.get("role") not in ROLES:
                errs.append(f"{pid}: bad role {l}")
    return errs


def main(paths):
    con = duckdb.connect(str(DB))
    cmap = code_map(con)
    unknown, rows, errs, tagged, full_text = {}, [], [], set(), set()
    for p in paths:
        p = pathlib.Path(p)
        batch = ROOT / "batches" / p.name
        for alt in ("data/raw/pass2/batches", "data/raw/fullrun/batches"):  # git-ignored batch folders
            if not batch.exists():
                batch = ROOT / alt / p.name
        batch_ids = [json.loads(l)["paper_id"] for l in open(batch)]
        ans = [json.loads(l) for l in open(p)]
        tagged.update(a["paper_id"] for a in ans)
        errs += validate(ans, batch_ids, p.name)
        batch_id = p.stem
        con.execute("delete from fact_paper_language where batch_id = ?", [batch_id])
        if batch_id.startswith("pass2"):  # a full-text label replaces the abstract label
            full_text.update(a["paper_id"] for a in ans)
        for a in ans:
            if not a.get("in_scope"):
                continue
            cats = a.get("categories") or ["survey_other"]
            seen = set()
            for l in a.get("languages", []):
                if l.get("role") != "studied":
                    continue
                code = cmap.get(l["code"])
                if code is None:
                    unknown[l["code"]] = l.get("name")
                    continue
                for c in cats:
                    if (code, c) not in seen:
                        seen.add((code, c))
                        rows.append((a["paper_id"], code, c, "studied", "claude", batch_id))
    # every paper Claude has judged, in scope or not, so the site never falls back to the
    # keyword dictionary for it
    con.execute("create table if not exists claude_tagged (paper_id varchar primary key)")
    tag_df = pd.DataFrame({"paper_id": sorted(tagged)})
    con.execute("insert or ignore into claude_tagged select paper_id from tag_df")
    if errs:
        print("VALIDATION ERRORS:", *errs[:30], sep="\n  ")
    # papers taken out by the owner's resource rule (batches/exclusions/*.jsonl)
    excl = {json.loads(l)["paper_id"] for f in sorted((ROOT / "batches/exclusions").glob("*.jsonl"))
            for l in open(f) if l.strip()}
    # a full-text label replaces the abstract label; set-based deletes (row-by-row is slow in DuckDB)
    ft_df = pd.DataFrame({"paper_id": sorted(full_text)})
    ex_df = pd.DataFrame({"paper_id": sorted(excl)})
    con.execute("delete from fact_paper_language where batch_id not like 'pass2%' and paper_id in (select paper_id from ft_df)")
    rows = [r for r in rows if r[0] not in excl and (r[0] not in full_text or r[5].startswith("pass2"))]
    rows_df = pd.DataFrame(rows, columns=["paper_id", "language", "category", "role", "label_source", "batch_id"])
    con.execute("insert or replace into fact_paper_language select * from rows_df")
    con.execute("delete from fact_paper_language where paper_id in (select paper_id from ex_df)")
    print(f"excluded {len(excl)} papers by owner rules")
    print(f"loaded {len(rows)} rows from {len(paths)} files")
    if unknown:
        print("codes not in dim_language:", unknown)
    con.close()
    return 1 if errs else 0


if __name__ == "__main__":
    # pilot_ (abstract pass) first, then pass2_ (full text), so the second pass wins
    ans = sorted(glob.glob(str(ROOT / "batches/answers/*.jsonl")))
    args = sys.argv[1:] or [a for a in ans if not pathlib.Path(a).name.startswith("pass2")] + \
        [a for a in ans if pathlib.Path(a).name.startswith("pass2")]
    sys.exit(main(args))
