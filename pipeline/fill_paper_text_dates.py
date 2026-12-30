"""Fill dates for ACL papers that only have a year, from the date printed in the paper itself.

Usage: python pipeline/fill_paper_text_dates.py <duckdb file> <cache dir>

Downloads the first page text of each `year_only` ACL paper (PDF from aclanthology.org, converted with
pdftotext; only the text of page 1 is kept in <cache dir>) and looks for a publication date such as
TACL's "Published 1/2024". Found dates become date_type = 'paper_text' (first day of that month).
PDFs are not kept or committed.
"""
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import duckdb

MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"])}
PATTERNS = [
    re.compile(r"Published\s*:?\s*(\d{1,2})/(\d{4})", re.I),                       # TACL: Published 1/2024
    re.compile(r"Published\s*:?\s*(?:\d{1,2}\s+)?([A-Za-z]+)\s+(\d{4})", re.I),     # Published (on) 12 March 2024
    re.compile(r"(?:Date of publication|Publication date)\s*:?\s*(?:\d{1,2}\s+)?([A-Za-z]+)\s+(\d{4})", re.I),
]


def month_of(token):
    if token.isdigit():
        n = int(token)
        return n if 1 <= n <= 12 else None
    return MONTHS.get(token.lower()) or next((v for k, v in MONTHS.items() if token.lower().startswith(k[:3])), None)


def first_page_text(pid, cache: Path):
    txt = cache / f"{pid}.txt"
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="ignore")
    url = f"https://aclanthology.org/{pid}.pdf"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            pdf = r.read()
    except Exception as e:
        print(f"{pid}: {e}", file=sys.stderr)
        return ""
    finally:
        time.sleep(1.0)
    with tempfile.NamedTemporaryFile(suffix=".pdf") as fh:
        fh.write(pdf)
        fh.flush()
        out = subprocess.run(["pdftotext", "-l", "1", fh.name, "-"], capture_output=True, text=True).stdout
    txt.write_text(out, encoding="utf-8")
    return out


def main(db, cache):
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db)
    todo = con.execute("select paper_id, year from papers where source = 'acl' and date_type = 'year_only' order by paper_id").fetchall()
    found = 0
    for pid, year in todo:
        text = first_page_text(pid, cache)
        for p in PATTERNS:
            m = p.search(text)
            if not m:
                continue
            mon, yr = month_of(m.group(1)), int(m.group(2))
            # accept dates within a year of the volume year (issues can straddle years)
            if mon and abs(yr - year) <= 1:
                con.execute("update papers set month = ?, pub_date = make_date(?, ?, 1), date_type = 'paper_text' where paper_id = ?",
                            [mon, yr, mon, pid])
                found += 1
                break
    print(f"{len(todo)} year-only papers, {found} dated from the paper text", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
