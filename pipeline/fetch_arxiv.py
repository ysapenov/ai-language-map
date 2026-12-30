"""Download arXiv cs.CL metadata month by month through the arXiv query API.

Usage: python pipeline/fetch_arxiv.py <out dir> <first year> <last year> [category query]

The category query defaults to cs.CL. For the extra categories the collection uses
  cat:cs.LG+ANDNOT+cat:cs.CL   and   cat:cs.AI+ANDNOT+cat:cs.CL
(one ANDNOT only: the API gives inconsistent counts with two, or with grouped OR terms).

Pages of up to 1000 entries are saved as XML under <out dir>/YYYY-MM/page-NNNNN.xml, so a run can be
resumed. arXiv asks for at most one request every three seconds; this script waits 3.5 s.
arXiv metadata is CC0 (https://info.arxiv.org/help/api/tou.html).
"""
import re
import sys
import time
import urllib.request
from calendar import monthrange
from pathlib import Path

API = "https://export.arxiv.org/api/query"
PAGE = 1000


def fetch(url):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:  # network hiccup or 503: back off and retry
            print(f"retry {attempt + 1}: {e}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"failed: {url}")


def main(out, y0, y1, cats=None):
    out = Path(out)
    for y in range(int(y0), int(y1) + 1):
        for m in range(1, 13):
            d = out / f"{y}-{m:02d}"
            if (d / "DONE").exists():
                continue
            d.mkdir(parents=True, exist_ok=True)
            last = monthrange(y, m)[1]
            date = f"submittedDate:%5B{y}{m:02d}010000+TO+{y}{m:02d}{last}2359%5D"
            # cs.CL keeps its original query; other categories put the date first, the order the API handles reliably
            q = f"cat:cs.CL+AND+{date}" if not cats else f"{date}+AND+{cats}"
            start, total = 0, None
            while total is None or start < total:
                f = d / f"page-{start:05d}.xml"
                if f.exists():
                    body = f.read_bytes()
                else:
                    url = f"{API}?search_query={q}&start={start}&max_results={PAGE}&sortBy=submittedDate&sortOrder=ascending"
                    body = fetch(url)
                    time.sleep(3.5)
                    f.write_bytes(body)
                t = re.search(rb"<opensearch:totalResults[^>]*>(\d+)<", body)
                total = int(t.group(1)) if t else 0
                n = body.count(b"<entry>")
                if n == 0 and start < total:
                    # the API sometimes returns an empty page; retry once
                    f.unlink()
                    time.sleep(5)
                    continue
                start += PAGE
            (d / "DONE").write_text(str(total))
            print(f"{y}-{m:02d}: {total}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
