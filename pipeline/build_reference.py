"""Build language and country reference tables.

Usage: python pipeline/build_reference.py <linguameta dir> <glottolog languages.csv> <duckdb file> <out dir>

Inputs:
  - LinguaMeta (https://github.com/google-research/url-nlp/tree/main/linguameta): linguameta.tsv, data/*.json
  - Glottolog CLDF languages.csv (https://github.com/glottolog/glottolog-cldf)
Outputs:
  - DuckDB tables `languages`, `language_country`, `country_main_language`
  - <out dir>/country_main_language.csv  (one state language per country, with the rule applied)
  - <out dir>/languages.csv               (slim language list with codes, names, coordinates)
Overrides for countries where the constitution names a state language that differs from the
"most speakers" result live in data/reference/country_overrides.csv and are applied first.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import duckdb

ENGLISH = "en"


def main(lm_dir, glotto_csv, db, out_dir):
    lm_dir, out_dir = Path(lm_dir), Path(out_dir)
    tsv = list(csv.DictReader(open(lm_dir / "linguameta.tsv", encoding="utf-8"), delimiter="\t"))
    by_code = {r["bcp_47_code"]: r for r in tsv}
    glotto = {r["Glottocode"]: r for r in csv.DictReader(open(glotto_csv, encoding="utf-8"))}

    # --- languages
    langs = []
    for r in tsv:
        g = glotto.get(r["glottocode"]) or {}
        langs.append({
            "code": r["bcp_47_code"],
            "iso639_3": r["iso_639_3_code"] or None,
            "glottocode": r["glottocode"] or None,
            "name": r["english_name"],
            "endonym": r["endonym"] or None,
            "speakers": int(r["estimated_number_of_speakers"]) if r["estimated_number_of_speakers"] else None,
            "is_macrolanguage": r["is_macrolanguage"] == "True",
            "macrolanguage": r["macrolanguage_bcp_47_code"] or None,
            "map_language": None,
            "latitude": float(g["Latitude"]) if g.get("Latitude") else None,
            "longitude": float(g["Longitude"]) if g.get("Longitude") else None,
            "family_glottocode": g.get("Family_ID") or None,
            "macroarea": g.get("Macroarea") or None,
        })

    # --- language x country from the per-language JSON files (map_language is filled after macro() exists)
    lc = {}
    for f in sorted((lm_dir / "data").glob("*.json")):
        if f.name == "locales.json":
            continue
        d = json.load(open(f, encoding="utf-8"))
        code = d.get("bcp_47_code") or f.stem
        for x in d.get("language_script_locale", []):
            loc = (x.get("locale") or {}).get("iso_3166_code")
            if not loc or loc == "xxxx":
                continue
            loc = loc.upper()
            key = (code, loc)
            e = lc.setdefault(key, {"code": code, "country": loc, "speakers": None,
                                    "official": False, "regional_official": False, "de_facto_official": False})
            sp = (x.get("speaker_data") or {}).get("number_of_speakers")
            if sp and (e["speakers"] is None or sp > e["speakers"]):
                e["speakers"] = sp
            st = x.get("official_status") or {}
            e["official"] |= bool(st.get("has_official_status"))
            e["regional_official"] |= bool(st.get("has_regional_official_status"))
            e["de_facto_official"] |= bool(st.get("has_de_facto_official_status"))

    locales = json.load(open(lm_dir / "data" / "locales.json", encoding="utf-8"))["locale_map"]
    countries = {m["locale"]["locale_code"].upper(): m["locale"]["locale_name"]
                 for m in locales if len(m["locale"]["locale_code"]) == 2 and m["locale"]["locale_code"].isalpha()}

    groups = {}
    gpath = out_dir / "language_groups.csv"
    if gpath.exists():
        for r in csv.DictReader(open(gpath, encoding="utf-8")):
            groups[r["code"]] = r

    reviewed = set()
    rpath = out_dir / "country_reviews.csv"
    if rpath.exists():
        reviewed = {r["country"]: r["note"] for r in csv.DictReader(open(rpath, encoding="utf-8"))}

    overrides = {}
    ov_path = out_dir / "country_overrides.csv"
    if ov_path.exists():
        for r in csv.DictReader(open(ov_path, encoding="utf-8")):
            overrides[r["country"]] = r

    # Individual languages are folded into their macrolanguage (cmn -> zh, arb -> ar) because papers
    # usually name the macrolanguage. Indonesian stays separate from Malay.
    keep_individual = {"id"}

    def macro(code):
        if code in groups:
            return groups[code]["group"]
        if code in keep_individual:
            return code
        r = by_code.get(code) or {}
        return r.get("macrolanguage_bcp_47_code") or code

    def speakers_in(cc, code):
        return sum((e["speakers"] or 0) for e in per_country.get(cc, []) if macro(e["code"]) == code)

    for l in langs:
        l["map_language"] = macro(l["code"])

    per_country = defaultdict(list)
    for e in lc.values():
        per_country[e["country"]].append(e)

    rows = []
    for cc, name in sorted(countries.items()):
        cand = per_country.get(cc, [])
        ov = overrides.get(cc)
        official = [e for e in cand if e["official"]]
        tier = "official"
        if not official:
            official, tier = [e for e in cand if e["de_facto_official"]], "de facto official"
        if not official:
            official, tier = cand, "most speakers (no official language recorded)"
        non_en = [e for e in official if macro(e["code"]) != ENGLISH]
        pool = non_en or official
        pool = sorted(pool, key=lambda e: (e["speakers"] or 0), reverse=True)
        n_official_non_en = len({macro(e["code"]) for e in cand if e["official"] and macro(e["code"]) != ENGLISH})
        if ov:
            # an empty language in an override means "not enough data": the country is shown grey
            code, rule = (ov["language"] or None), f"override: {ov['reason']}"
        elif pool:
            code = macro(pool[0]["code"])
            rule = tier if not non_en or len(non_en) == len(official) else f"{tier}, non-English preferred"
            if len(pool) > 1:
                rule += ", most speakers"
        else:
            code, rule = None, "no language data"
        others = sorted({macro(e["code"]) for e in cand if e["official"]} - {code})
        en_bigger = bool(code and code != ENGLISH and speakers_in(cc, ENGLISH) > speakers_in(cc, code))
        rows.append({
            "country": cc,
            "country_name": name,
            "language": code,
            "language_name": next((g["group_name"] for g in groups.values() if g["group"] == code), None)
                             or ((by_code.get(code) or {}).get("english_name") if code else None),
            "iso639_3": (by_code.get(code) or {}).get("iso_639_3_code") if code else None,
            "rule": rule,
            "other_official": " ".join(others),
            "needs_review": bool(not ov and cc not in reviewed and (n_official_non_en >= 2 or en_bigger)),
            "review_reason": reviewed.get(cc, "") if (ov or cc in reviewed) else "; ".join(x for x in [
                "several official languages" if n_official_non_en >= 2 else "",
                "more English speakers recorded" if en_bigger else ""] if x),
        })

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "country_main_language.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(out_dir / "languages.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(langs[0]))
        w.writeheader()
        w.writerows(langs)

    con = duckdb.connect(db)
    con.execute(f"create or replace table languages as select * from read_csv_auto('{out_dir / 'languages.csv'}', header=true)")
    con.execute(f"create or replace table country_main_language as select * from read_csv_auto('{out_dir / 'country_main_language.csv'}', header=true)")
    con.execute("create or replace table language_country (code varchar, country varchar, speakers bigint, official boolean, regional_official boolean, de_facto_official boolean)")
    con.executemany("insert into language_country values (?,?,?,?,?,?)",
                    [(e["code"], e["country"], e["speakers"], e["official"], e["regional_official"], e["de_facto_official"]) for e in lc.values()])
    print(f"{len(langs)} languages, {len(lc)} language-country pairs, {len(rows)} countries, "
          f"{sum(r['needs_review'] for r in rows)} need review", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:5])
