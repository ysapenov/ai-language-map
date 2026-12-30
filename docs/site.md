# Site specification (MVP)

Static site on GitHub Pages: plain HTML and D3 (no build step), country shapes from Natural Earth 1:50m. `pipeline/export_site.py` writes the data to `site/data/`; `.github/workflows/pages.yml` publishes `site/` at https://ysapenov.github.io/ai-language-map/ on every push to main once Pages is set to "GitHub Actions" in the repository settings. While Pages publishes from the main branch instead, the root `index.html` redirects to `site/`. All paths in the site are relative, so it works under `/ai-language-map/`. A personal page at https://ysapenov.github.io/ would live in a separate repository named `ysapenov.github.io`; this project site stays at `/ai-language-map/` either way.

Run locally: `python -m http.server -d site 8000`, then open http://localhost:8000.

Status (Dec 30, 2026): skeleton built on draft data (dictionary pass plus the 500 pilot papers): map with tooltip and filters, a table view of the same numbers, country page with monthly chart, category breakdown and paper list (newest 200), Method and About pages. Countries that share a state language share one data file (`site/data/language/<code>.json`).

## World map
- Heatmap of countries, red → yellow → green (owner's choice: red = fewest papers, green = most), 12 quantile steps (4 shades each of red, yellow and green) with about the same number of countries per step, recomputed in the browser from the current data and filters; countries with no papers are grey. Colour = number of papers about the country's state language (`dim_country.state_language`, matched through `dim_language.map_language`).
- Hover tooltip for a country:
  - country name
  - state language
  - number of papers
  - papers by each of the 6 categories
  - latest month with a publication
- Filters: "generative LLMs only", "5 languages or fewer per paper".

## Country page (click on a country)
- List of papers, newest first: date, title (link to the paper), venue, categories.
- Month-by-month chart of papers since January 2020 (`dim_date`, empty months shown as zero). Every paper has a month; the chart notes how many months are estimates (`issue_estimate`).
- Breakdown by category.

## Method page
- Inclusion rule, categories, country rule, date rules, tagging and measured accuracy (see `docs/methodology.md`).

## About page
- Purpose of the project and its link to [mmPISA-bench](https://github.com/ysapenov/mmPisa-bench).

**Updates and browser cache.** GitHub Pages lets browsers keep a file for 10 minutes. `pipeline/stamp_site.py` gives every script and style a new `?v=` version, and data files are fetched with `cache: "no-cache"`, so a reload after a deploy shows the new site. The Method page reads its figures from `site/data/pipeline.json` (`pipeline/export_pipeline_stats.py`), so they are never typed by hand.

**Languages page.** `languages.html` lists every language that papers study (from `site/data/languages.json`), not only the state languages on the map: ISO 639-3 code, Glottolog family, LinguaMeta speakers, papers, papers per million speakers, main category and the countries where it is the map language. It can be searched and sorted by every column. Each language opens `country.html?l=<code>` with its monthly chart and paper list.
