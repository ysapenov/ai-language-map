"""Download full texts (PDF -> text with pdftotext) for the papers in a CSV with paper_id and source.

Usage: python pipeline/fetch_fulltext.py <csv> <out dir>

ACL papers come from aclanthology.org, arXiv papers from export.arxiv.org. Only the text is kept,
in <out dir>/<paper_id>.txt (ignored by git); PDFs are not stored.
"""
import csv
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path


def main(src, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    ok = 0
    for r in csv.DictReader(open(src, encoding="utf-8")):
        pid = r["paper_id"]
        dest = out / f"{pid.replace('/', '_')}.txt"
        if dest.exists() and dest.stat().st_size > 1000:
            ok += 1
            continue
        url = f"https://aclanthology.org/{pid}.pdf" if r["source"] == "acl" else f"https://export.arxiv.org/pdf/{pid}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ai-language-map research crawler"})
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    pdf = resp.read()
            except urllib.error.HTTPError as e:
                # export.arxiv.org answers 404 for some ids without a version; the v1 PDF is there
                if e.code != 404 or r["source"] == "acl":
                    raise
                time.sleep(3.5)
                req = urllib.request.Request(url + "v1", headers={"User-Agent": "ai-language-map research crawler"})
                with urllib.request.urlopen(req, timeout=90) as resp:
                    pdf = resp.read()
            with tempfile.NamedTemporaryFile(suffix=".pdf") as fh:
                fh.write(pdf)
                fh.flush()
                text = subprocess.run(["pdftotext", "-layout", fh.name, "-"], capture_output=True, text=True).stdout
            dest.write_text(text, encoding="utf-8")
            ok += 1
        except Exception as e:
            print(f"{pid}: {e}", file=sys.stderr)
        time.sleep(3.5 if r["source"] == "arxiv" else 1.0)
    print(f"{ok} texts ready in {out}", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
