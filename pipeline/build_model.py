"""Create the star schema in DuckDB and export the small tables that are committed.

Usage: python pipeline/build_model.py <duckdb file> <repo root>

Tables
  fact_paper_language  one row per paper x language x category (filled in later stages)
  dim_paper            papers with pub_date and date_type (abstracts stay local, not exported)
  dim_language         languages, with map_language = macrolanguage used on the map
  dim_country          one state language per country (bridge country -> language)
  dim_category         the six categories
  dim_date             one row per month, so months without papers show as zero
"""
import sys
from pathlib import Path

import duckdb

CATEGORIES = [
    ("pretraining_adaptation", "Pre-training and adaptation", "Training a model from scratch or continuing pre-training on the language, extending the tokenizer"),
    ("task_finetuning", "Task fine-tuning", "Instruction tuning or fine-tuning on a specific task in the language"),
    ("evaluation", "Model evaluation", "Evaluating existing models on the language without a new dataset"),
    ("dataset_benchmark", "Dataset or benchmark", "Creating a corpus, annotation or test set for the language"),
    ("analysis", "Analysis", "Tokenisation, bias, interpretability, cross-lingual transfer"),
    ("survey_other", "Survey and other", "Surveys, tools, position papers"),
]


def main(db, root):
    root = Path(root)
    con = duckdb.connect(db)
    con.execute("create or replace table dim_category (category varchar primary key, name varchar, description varchar, sort_order integer)")
    con.executemany("insert into dim_category values (?,?,?,?)", [(c, n, d, i + 1) for i, (c, n, d) in enumerate(CATEGORIES)])

    con.execute("""
        create or replace table dim_date as
        select cast(d as date) as month_start, year(d) as year, month(d) as month, strftime(d, '%Y-%m') as year_month
        from range(date '2020-01-01', date_trunc('month', current_date) + interval 1 month, interval 1 month) t(d)
    """)

    con.execute("""
        create or replace table dim_paper as
        select paper_id, source, title, year, month, pub_date, date_type,
               date_trunc('month', pub_date)::date as month_start, venues, booktitle, doi, url,
               abstract is not null as has_abstract
        from papers
    """)

    con.execute("""
        create or replace table dim_language as
        select code, iso639_3, glottocode, name, endonym, speakers, is_macrolanguage, macrolanguage,
               case when code = 'id' then code else coalesce(macrolanguage, code) end as map_language,
               latitude, longitude, family_glottocode, macroarea
        from languages
    """)

    con.execute("""
        create or replace table dim_country as
        select country, country_name, language as state_language, language_name, iso639_3, rule,
               other_official, needs_review, review_reason
        from country_main_language
    """)

    con.execute("""
        create table if not exists fact_paper_language (
            paper_id varchar, language varchar, category varchar,
            role varchar,            -- studied | mentioned
            label_source varchar,    -- dictionary | claude | manual
            batch_id varchar,
            primary key (paper_id, language, category))
    """)

    out = root / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    con.execute(f"copy dim_paper to '{out / 'dim_paper.parquet'}' (format parquet, compression zstd)")
    con.execute(f"copy dim_category to '{out / 'dim_category.csv'}' (header)")
    con.execute(f"copy (select date_type, count(*) as papers from dim_paper group by 1 order by 2 desc) to '{out / 'date_type_counts.csv'}' (header)")
    for t in ["dim_paper", "dim_language", "dim_country", "dim_category", "dim_date", "fact_paper_language"]:
        print(t, con.execute(f"select count(*) from {t}").fetchone()[0], file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
