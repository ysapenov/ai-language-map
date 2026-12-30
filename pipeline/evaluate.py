"""Compare abstract-only Claude tags with the gold set (gold/gold.jsonl).

Gold labels come from full texts; the tags under test come from title and
abstract only (batches/answers). Writes gold/pilot_eval.md and prints it.
Until the owner has checked gold/owner_check.md the numbers are provisional.
"""
import glob, json, pathlib
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = ROOT / "data/raw/ai_language_map.duckdb"


def load(paths):
    out = {}
    for p in paths:
        for l in open(p):
            a = json.loads(l)
            out[a["paper_id"]] = a
    return out


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def report(gold, pred, to_map, fold, title):
    def langs(a, level):
        s = set()
        for l in a.get("languages", []):
            if l.get("role") != "studied":
                continue
            c = l["code"]
            if level == "map":
                c = fold.get(c) or to_map.get(c, c)
            s.add(c)
        return s

    ids = [i for i in gold if i in pred]
    n = len(ids)
    scope_ok = sum(gold[i]["in_scope"] == pred[i]["in_scope"] for i in ids)
    both = [i for i in ids if gold[i]["in_scope"] and pred[i]["in_scope"]]
    lines = [f"## {title}", "",
             f"Claude tags vs full-text gold labels, {n} papers.", ""]
    lines.append(f"- **In scope:** {scope_ok}/{n} agree ({scope_ok/n:.0%}).")
    for level in ("code", "map"):
        tp = fp = fn = exact = 0
        for i in both:
            g, p = langs(gold[i], level), langs(pred[i], level)
            tp += len(g & p); fp += len(p - g); fn += len(g - p); exact += g == p
        P, R, F = prf(tp, fp, fn)
        name = "ISO 639-3" if level == "code" else "map language"
        lines.append(f"- **Studied languages, {name}:** precision {P:.2f}, recall {R:.2f}, "
                     f"F1 {F:.2f}; exact set match {exact}/{len(both)}.")
    tp = fp = fn = exact = 0
    for i in both:
        g, p = set(gold[i]["categories"]), set(pred[i]["categories"])
        tp += len(g & p); fp += len(p - g); fn += len(g - p); exact += g == p
    P, R, F = prf(tp, fp, fn)
    lines.append(f"- **Categories:** precision {P:.2f}, recall {R:.2f}, F1 {F:.2f}; "
                 f"exact set match {exact}/{len(both)}.")
    per = {}
    for i in both:
        g, p = set(gold[i]["categories"]), set(pred[i]["categories"])
        for c in g | p:
            d = per.setdefault(c, [0, 0, 0])
            d[0] += c in g and c in p; d[1] += c in p and c not in g; d[2] += c in g and c not in p
    lines.append("")
    lines.append("| category | precision | recall | F1 | gold count |")
    lines.append("|---|---|---|---|---|")
    for c, (a, b, d) in sorted(per.items(), key=lambda x: -(x[1][0] + x[1][2])):
        P, R, F = prf(a, b, d)
        lines.append(f"| {c} | {P:.2f} | {R:.2f} | {F:.2f} | {a + d} |")
    lines.append("")
    gen = sum(gold[i]["generative_llm"] == pred[i]["generative_llm"] for i in both)
    lines.append(f"- **Generative LLM flag:** {gen}/{len(both)} agree.")
    lns = sum(bool(pred[i].get("language_not_stated")) for i in both)
    lines.append(f"- **Language still not stated:** {lns}/{len(both)} in-scope papers.")
    lines.append("")
    lines.append("Disagreements on scope:")
    for i in ids:
        if gold[i]["in_scope"] != pred[i]["in_scope"]:
            lines.append(f"- {i}: gold {gold[i]['in_scope']}, abstract {pred[i]['in_scope']} "
                         f"({gold[i].get('title','')[:80]})")
    return lines


def main():
    gold = load([ROOT / "gold/gold.jsonl"])
    pred1 = load(sorted(glob.glob(str(ROOT / "batches/answers/pilot_*.jsonl"))))
    pred = dict(pred1)
    pred.update(load(sorted(glob.glob(str(ROOT / "batches/answers/pass2_*.jsonl")))))
    con = duckdb.connect(str(DB), read_only=True)
    to_map = {}
    for code, iso, mp in con.execute("select code, iso639_3, map_language from dim_language").fetchall():
        for k in (code, iso):
            if k:
                to_map.setdefault(k, mp or code)
    # varieties that should fold into one map language even when not in LinguaMeta
    fold = {"acx": "ar", "afb": "ar", "aeb": "ar", "arz": "ar", "ary": "ar", "apc": "ar",
            "cmn": "zh", "yue": "zh", "lzh": "zh"}

    head = ["# Pilot evaluation (provisional)", "",
            "Provisional until the owner has checked 20 gold papers (gold/owner_check.md). "
            "Gold labels come from full texts.", ""]
    lines = head + report(gold, pred1, to_map, fold, "Abstract pass only")
    lines += [""] + report(gold, pred, to_map, fold,
                           "Abstract pass + full-text second pass (papers whose abstract doesn't list languages)")
    txt = "\n".join(lines) + "\n"
    (ROOT / "gold/pilot_eval.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
