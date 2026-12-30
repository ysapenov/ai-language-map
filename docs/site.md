# Site specification (MVP)

Static site on GitHub Pages (Observable Framework + MapLibre GL, country shapes from Natural Earth).

## World map
- Heatmap of countries. Colour = number of papers about the country's state language (`dim_country.state_language`, matched through `dim_language.map_language`).
- Hover tooltip for a country:
  - country name
  - state language
  - number of papers
  - papers by each of the 6 categories
  - latest month with a publication
- Filters: "generative LLMs only", "5 languages or fewer per paper".

## Country page (click on a country)
- List of papers, newest first: date, title (link to the paper), venue, categories.
- Month-by-month chart of papers since January 2020 (`dim_date`, empty months shown as zero). Papers with `date_type = year_only` are counted in the yearly total, and the chart says how many it leaves out.
- Breakdown by category.

## Method page
- Inclusion rule, categories, country rule, date rules, tagging and measured accuracy (see `docs/methodology.md`).

## About page
- Purpose of the project and its link to [mmPISA-bench](https://github.com/ysapenov/mmPisa-bench).
