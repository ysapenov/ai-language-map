"""Write batches of titles and abstracts for the Claude tagging pass.

Usage:
  python pipeline/make_batches.py <duckdb file> <out dir> <prefix> <batch size> --ids <file with one paper_id per line>
  python pipeline/make_batches.py <duckdb file> <out dir> <prefix> <batch size> --sample <n> --exclude <file>

Each batch is a JSONL file: {"paper_id", "title", "abstract", "dictionary_candidates"}.
Answers go to <out dir>/answers/<same name>, one JSON object per paper, in the format of gold/GUIDELINES.md
(evidence may be short). Load them with pipeline/load_answers.py.
"""
import argparse
import json
from pathlib import Path

import duckdb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("db"); ap.add_argument("out"); ap.add_argument("prefix"); ap.add_argument("size", type=int)
    ap.add_argument("--ids"); ap.add_argument("--sample", type=int); ap.add_argument("--exclude")
    a = ap.parse_args()
    con = duckdb.connect(a.db, read_only=True)
    if a.ids:
        ids = [l.strip() for l in open(a.ids) if l.strip()]
    else:
        excl = {l.strip() for l in open(a.exclude)} if a.exclude else set()
        con.execute("select setseed(0.4)")
        ids = [r[0] for r in con.execute(
            "select paper_id from papers join paper_scope using (paper_id) where abstract is not null "
            "and lm_or_data_keyword order by random()").fetchall() if r[0] not in excl][: a.sample]
    cands = {}
    for pid, name in con.execute("select paper_id, name from paper_language_candidate").fetchall():
        cands.setdefault(pid, []).append(name)
    meta = {r[0]: r[1:] for r in con.execute("select paper_id, title, abstract from papers").fetchall()}
    out = Path(a.out); (out / "answers").mkdir(parents=True, exist_ok=True)
    for b in range(0, len(ids), a.size):
        with open(out / f"{a.prefix}_{b // a.size + 1:04d}.jsonl", "w", encoding="utf-8") as fh:
            for pid in ids[b:b + a.size]:
                t, ab = meta[pid]
                fh.write(json.dumps({"paper_id": pid, "title": t, "abstract": ab,
                                     "dictionary_candidates": sorted(set(cands.get(pid, [])))}, ensure_ascii=False) + "\n")
    print(f"{len(ids)} papers in {(len(ids) + a.size - 1) // a.size} batches")


if __name__ == "__main__":
    main()
