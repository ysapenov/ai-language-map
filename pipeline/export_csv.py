"""Write CSV downloads to site/data/csv/ from the site's JSON (run after export_site.py).

  papers.csv          one row per paper on the map: id, title, month, date type, venue, link, generative LLM, number of languages
  paper_language.csv  one row per paper and studied language: categories and label source (claude or dictionary)
  countries.csv       the map table: state language, papers, papers per million speakers, categories
  languages.csv       the languages table

Data licence: CC BY 4.0.
"""
import csv, json, pathlib

SITE = pathlib.Path(__file__).resolve().parents[1] / "site/data"
OUT = SITE / "csv"
OUT.mkdir(exist_ok=True)
MIN_PAPERS = 10  # per-million rate only with at least 10 papers (owner's rule)
CATS = ["pretraining_adaptation", "task_finetuning", "evaluation", "dataset_benchmark", "analysis", "survey_other"]


def write(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


langs = json.loads((SITE / "languages.json").read_text())["languages"]
summary = json.loads((SITE / "summary.json").read_text())
papers, links = {}, []
for l in langs:
    for p in json.loads((SITE / "language" / f"{l['code']}.json").read_text())["papers"]:
        papers.setdefault(p["id"], [p["id"], p["title"], p["date"][:7] if p["date_type"] != "year_only" else p["date"][:4],
                                    p["date_type"], p["venue"], p["url"],
                                    "" if p["generative"] is None else str(bool(p["generative"])).lower(), p["n_languages"]])
        links.append([p["id"], l["code"], l["iso639_3"] or "", l["name"], ";".join(p["categories"]), p["source"]])
write("papers.csv", ["paper_id", "title", "month", "date_type", "venue", "url", "generative_llm", "n_languages"],
      sorted(papers.values(), key=lambda r: (r[2], r[0]), reverse=True))
write("paper_language.csv", ["paper_id", "language_code", "iso639_3", "language", "categories", "label_source"],
      sorted(links))
rows = []
for iso, c in sorted(summary["countries"].items(), key=lambda kv: kv[1]["name"]):
    per_m = round(c["papers"] / (c["speakers"] / 1e6), 3) if c.get("speakers") and c["papers"] >= MIN_PAPERS else ""
    rows.append([iso, c["name"], c["language"], c["language_code"], c["papers"], c.get("speakers") or "", per_m,
                 c["categorised"], *[c["categories"][k] for k in CATS], c["latest_month"] or ""])
write("countries.csv", ["country_iso2", "country", "state_language", "language_code", "papers", "speakers",
                        "papers_per_million_speakers", "papers_tagged", *CATS, "latest_month"], rows)
write("languages.csv", ["language_code", "iso639_3", "language", "family", "speakers", "papers",
                        "papers_per_million_speakers", "papers_tagged", "generative_llm_papers", *CATS,
                        "latest_month", "map_countries"],
      [[l["code"], l["iso639_3"] or "", l["name"], l["family"] or "", l["speakers"] or "", l["papers"],
        round(l["papers"] / (l["speakers"] / 1e6), 3) if l["speakers"] and l["papers"] >= MIN_PAPERS else "", l["tagged"], l["generative"],
        *[l["categories"][k] for k in CATS], l["latest_month"] or "", ";".join(l["countries"])] for l in langs])
