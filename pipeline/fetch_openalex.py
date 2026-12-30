"""Download Interspeech and ICASSP papers (2020 on) from OpenAlex, with abstracts.

Usage: python pipeline/fetch_openalex.py data/raw/openalex [from-year]

Writes <out>/interspeech.jsonl and <out>/icassp.jsonl: one OpenAlex work per line, trimmed to
id, doi, title, abstract (rebuilt from OpenAlex's inverted index), publication date, landing page.
OpenAlex source ids: Interspeech S4393918409, ICASSP S4363607879.
"""
import json, pathlib, subprocess, sys, time

SOURCES = {"interspeech": "S4393918409", "icassp": "S4363607879"}
FIELDS = "id,doi,title,publication_date,abstract_inverted_index,primary_location,type"


def abstract(inv):
    if not inv:
        return None
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def get(url):
    # curl rather than urllib: it follows the environment's proxy settings the same way as the other fetchers
    for attempt in range(5):
        r = subprocess.run(["curl", "-sSf", "--max-time", "60", url], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        time.sleep(2 ** attempt)  # network hiccups and rate limits: wait and retry
    raise RuntimeError(f"OpenAlex request failed: {r.stderr.strip()}")


def main(out, since="2020"):
    """OpenAlex lets anonymous clients page with page= up to 10,000 results (cursor paging needs a key),
    so each source is fetched one year at a time."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    years = range(int(since[:4]), time.gmtime().tm_year + 1)
    for name, sid in SOURCES.items():
        n = 0
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for year in years:
                page = 1
                while True:
                    d = get(f"https://api.openalex.org/works?filter=primary_location.source.id:{sid},publication_year:{year}"
                            f"&per-page=200&page={page}&select={FIELDS}")
                    for w in d["results"]:
                        loc = w.get("primary_location") or {}
                        f.write(json.dumps({"id": w["id"].rsplit("/", 1)[-1], "doi": w.get("doi"), "title": w.get("title"),
                                            "date": w.get("publication_date"), "type": w.get("type"),
                                            "url": loc.get("landing_page_url") or w.get("doi"),
                                            "abstract": abstract(w.get("abstract_inverted_index"))}, ensure_ascii=False) + "\n")
                        n += 1
                    if page * 200 >= d["meta"]["count"] or not d["results"]:
                        break
                    page += 1
                    time.sleep(0.1)
        print(name, n, file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
