"""Give a month to journal papers that the Anthology lists with a year only (TACL, D&D, TAL, NEJLT, JLCL).

Order of sources, recorded in date_type:
  journal_publication  OpenAlex publication_date for the paper's DOI (or exact title), when it
                       names a month and a day other than 1 January (1 January usually means
                       "year only" in OpenAlex)
  arxiv_preprint       submission month of the same paper on arXiv (normalised title match)
  issue_estimate       last resort, an estimate: issue n of N issues that year is dated to month
                       12*n/N (issue 1 of 3 -> April, 2 -> August, 3 -> December). Used for TAL,
                       whose issues carry no month in the Anthology, OpenAlex or Semantic Scholar
Usage: python pipeline/fill_journal_dates.py
"""
import json, re, time, urllib.parse, urllib.request, datetime, pathlib
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = {"User-Agent": "ai-language-map research crawler"}


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def openalex(doi, title):
    urls = []
    if doi:
        urls.append("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi))
    if title:
        urls.append("https://api.openalex.org/works?per-page=5&filter=title.search:" + urllib.parse.quote(title))
    for u in urls:
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception:
            continue
        items = d.get("results", [d]) if "results" in d else [d]
        for w in items:
            if "results" in d and norm(w.get("title")) != norm(title):
                continue
            pd = w.get("publication_date")
            if pd and not pd.endswith("-01-01"):
                return pd
        time.sleep(0.2)
    return None


def main():
    con = duckdb.connect(str(ROOT / "data/raw/ai_language_map.duckdb"))
    rows = con.execute("select paper_id, doi, title, year from papers where date_type = 'year_only' order by paper_id").fetchall()
    arx = {}
    for tn, pub in con.execute("select title_norm, published from arxiv_papers").fetchall():
        arx.setdefault(tn, pub)
    out = {}
    for pid, doi, title, year in rows:
        pd = openalex(doi, title)
        if pd and pd[:4] in (str(year), str(year - 1)):
            out[pid] = (pd[:7] + "-01", "journal_publication")
            continue
        a = arx.get(norm(title))
        if a is not None:
            out[pid] = (str(a)[:7] + "-01", "arxiv_preprint")
    # last resort: estimate from the issue number (volume id "<year>.<journal>-<issue>")
    rest = [r for r in rows if r[0] not in out]
    issues = {}
    for pid, _, _, year in rest:
        vol = pid.rsplit(".", 1)[0]
        j_, n = vol.rsplit("-", 1)
        issues.setdefault(j_, set()).add(int(n))
    for pid, _, _, year in rest:
        vol = pid.rsplit(".", 1)[0]
        j_, n = vol.rsplit("-", 1)
        total = max(max(issues[j_]), 3 if ".tal" in j_ else 1)
        m = max(1, min(12, round(12 * int(n) / total)))
        out[pid] = (f"{year}-{m:02d}-01", "issue_estimate")
    for pid, (d, t) in out.items():
        con.execute("update papers set pub_date = ?::date, month = month(?::date), date_type = ? where paper_id = ?", [d, d, t, pid])
    print({t: sum(1 for v in out.values() if v[1] == t) for t in ("journal_publication", "arxiv_preprint", "issue_estimate")})


if __name__ == "__main__":
    main()
