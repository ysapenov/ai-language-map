"""Give site scripts and styles a fresh ?v= version so browsers load the new files after a deploy.

GitHub Pages lets browsers cache files for 10 minutes; a new query string skips that cache.
Run before committing a site change.
"""
import datetime, pathlib, re

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
v = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M")
for f in list(SITE.glob("*.html")) + list(SITE.glob("*.js")):
    t = f.read_text()
    n = re.sub(r'(\.(?:js|css))\?v=[A-Za-z0-9]+', rf'\1?v={v}', t)
    if n != t:
        f.write_text(n)
print("site version", v)
