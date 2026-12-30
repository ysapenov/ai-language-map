"""Build second-pass (full-text) batches for papers whose abstract didn't list their languages.

Input: a CSV of paper_ids (selected from the abstract pass), texts in data/raw/pass2/text/,
abstract-pass answers in batches/answers/. Each record holds the abstract-pass languages and
an excerpt: the first 10,000 characters of the text plus up to 8,000 characters of later lines
that name a language or the word "language". Batches go to data/raw/pass2/batches/ (git-ignored,
because excerpts are full-text extracts); answers go to batches/answers/pass2_XXXX.jsonl.

Usage: python pipeline/make_pass2.py <selected.csv> [batch size] [prefix, default pass2]
       Papers without a text yet are skipped; batches already written are not rewritten.
"""
import csv, glob, json, re, sys, pathlib
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
HEAD, TAIL = 10_000, 8_000


def name_pattern():
    con = duckdb.connect(str(ROOT / "data/raw/ai_language_map.duckdb"), read_only=True)
    names = [n for (n,) in con.execute(
        "select distinct name from dim_language where speakers >= 1000000 and length(name) >= 4").fetchall()]
    names = sorted({re.escape(n) for n in names}, key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(names) + r")\b|languages?\b|\blang\.", re.I)


def excerpt(text, pat):
    text = re.sub(r"[ \t]+", " ", text)
    head, rest = text[:HEAD], text[HEAD:]
    keep, size = [], 0
    for line in rest.splitlines():
        line = line.strip()
        if len(line) > 3 and pat.search(line):
            if size + len(line) > TAIL:
                break
            keep.append(line); size += len(line) + 1
    return head + "\n[...later lines that name languages...]\n" + "\n".join(keep)


def main(sel, size=30, prefix="pass2"):
    size = int(size)
    pat = name_pattern()
    ans = {}
    for f in glob.glob(str(ROOT / "batches/answers/*.jsonl")):
        if pathlib.Path(f).name.startswith("pass2"):
            continue
        for l in open(f):
            a = json.loads(l); ans[a["paper_id"]] = a
    con = duckdb.connect(str(ROOT / "data/raw/ai_language_map.duckdb"), read_only=True)
    meta = {r[0]: r[1:] for r in con.execute("select paper_id, title, abstract from papers").fetchall()}
    out = ROOT / "data/raw/pass2/batches"; out.mkdir(parents=True, exist_ok=True)
    recs, missing = [], []
    for r in csv.DictReader(open(sel)):
        pid = r["paper_id"]
        tf = ROOT / "data/raw/pass2/text" / f"{pid.replace('/', '_')}.txt"
        if not tf.exists() or tf.stat().st_size < 1000:
            missing.append(pid); continue
        title, abstract = meta[pid]
        recs.append({"paper_id": pid, "title": title, "abstract": abstract,
                     "abstract_pass": {k: ans[pid].get(k) for k in ("languages", "categories", "generative_llm", "language_not_stated", "many_languages")},
                     "excerpt": excerpt(tf.read_text(errors="replace"), pat)})
    for k in range(0, len(recs), size):
        name = out / f"{prefix}_{k // size + 1:04d}.jsonl"
        if name.exists():
            continue
        with open(name, "w") as f:
            for rec in recs[k:k + size]:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"{len(recs)} papers in {(len(recs) + size - 1) // size} batches; no text: {missing}")


if __name__ == "__main__":
    main(*sys.argv[1:])
