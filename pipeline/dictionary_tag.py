"""Dictionary pass: find language names in titles and abstracts.

Usage: python pipeline/dictionary_tag.py <duckdb file> <linguameta dir> <repo root>

Writes the DuckDB table `paper_language_candidate` (paper_id, language, name, rule) and draft counts to
data/processed/draft_counts_by_language.csv and data/processed/draft_counts_by_country.csv.
These are candidates, not final labels: the Claude pass decides whether a language is studied and
which categories apply, and only then rows go to fact_paper_language.

Matching rules
  standalone  name of a language with >= 1M speakers, at least 4 letters, not in AMBIGUOUS:
              matched as a capitalised whole word
  contextual  any other name: only when followed by language(s), dialect(s), speech, text(s),
              corpus/corpora, data, speakers, Wikipedia, or written as "<name>-language";
              names that are also common English words need "language(s)" right after them
  Alternative English names from LinguaMeta are used only when they are rare words (zipf < 2.5).
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import duckdb
from wordfreq import zipf_frequency

# Names that are also common English words, places or people, so they only count in context.
AMBIGUOUS = {
    "Even", "Are", "So", "Mono", "Bai", "Ga", "Fon", "Tiv", "Ewe", "Lao", "Mari", "Pali", "Yi", "Nung",
    "Gun", "Bit", "Kim", "Lou", "Ali", "Day", "Dan", "Bena", "Rama", "Moro", "Ngas", "Male", "Mor",
    "Sea", "Pai", "Hu", "Ma", "Mal", "Ron", "Tai", "Shan", "Thai Song", "Mon", "Doe", "Para", "Sake",
    "Hung", "Lama", "Kaka", "Lele", "Mundari", "Standard", "Central", "Southern", "Northern", "Eastern",
    "Western", "Old", "Middle", "Classical", "Modern", "Sign", "Chamorro", "Domari", "Teke", "Sango",
    "Kanuri", "Avar", "Even", "Ainu", "Dogon", "Fang", "Kare", "Sora", "Aka", "Ma'di", "Kota", "Gond",
    "Sunda", "Batak", "Bari", "Bura", "Hadza", "Chin", "Naga", "Kurux", "Ho", "Mina", "Kissi", "Kono",
    "Laal", "Logo", "Mano", "Mende", "Basa", "Bassa", "Tem", "Ife", "Ika", "Anii", "Bole", "Gola",
    "Siamese",
}
CONTEXT = r"(?:languages?|dialects?|speech|texts?|corpus|corpora|data|speakers|Wikipedia)"


def names_for(lm_dir: Path):
    tsv = list(csv.DictReader(open(lm_dir / "linguameta.tsv", encoding="utf-8"), delimiter="\t"))
    names = defaultdict(set)  # name -> codes
    speakers = {}
    for r in tsv:
        code = r["bcp_47_code"]
        speakers[code] = int(r["estimated_number_of_speakers"] or 0)
        if r["english_name"]:
            names[r["english_name"]].add(code)
    for f in (lm_dir / "data").glob("*.json"):
        if f.name == "locales.json":
            continue
        d = json.load(open(f, encoding="utf-8"))
        code = d.get("bcp_47_code") or f.stem
        for n in d.get("name_data", []):
            nm = n.get("name") or ""
            # Alternative English names are noisy ("More", "African", "Canada"): keep only rare words.
            if n.get("bcp_47_code") == "en" and len(nm) >= 4 and nm not in AMBIGUOUS \
                    and zipf_frequency(nm.lower(), "en") < 2.5:
                names[nm].add(code)
    # one code per name: the language with most speakers
    best = {n: max(codes, key=lambda c: speakers.get(c, 0)) for n, codes in names.items()}
    return best, speakers


def main(db, lm_dir, root):
    lm_dir, root = Path(lm_dir), Path(root)
    best, speakers = names_for(lm_dir)
    standalone, contextual = {}, {}
    for name, code in best.items():
        if not re.fullmatch(r"[A-Z][A-Za-z'\- ]+", name):
            continue
        if speakers.get(code, 0) >= 1_000_000 and len(name) >= 4 and name not in AMBIGUOUS:
            standalone[name] = code
        elif len(name) >= 3 and zipf_frequency(name.lower(), "en") < 5:
            # very common words ("As", "Are", "To") are dropped: "As language models ..." is not Assan
            contextual[name] = code

    # Contextual names that are also common English words ("As", "Are", "To") need "language(s)" right after.
    common_ctx = {n for n in contextual if len(n) < 3 or zipf_frequency(n.lower(), "en") >= 3.5}
    max_len = max(len(n.split()) for n in list(standalone) + list(contextual))
    context_words = {"language", "languages", "dialect", "dialects", "speech", "text", "texts",
                     "corpus", "corpora", "data", "speakers", "wikipedia"}
    tok_re = re.compile(r"[A-Za-z][A-Za-z']*(?:-[A-Za-z']+)*")

    con = duckdb.connect(db)
    rows = con.execute("select paper_id, coalesce(title,'') || ' . ' || coalesce(abstract,'') from papers").fetchall()
    out = []
    for pid, text in rows:
        toks = tok_re.findall(text)
        seen = set()
        i = 0
        while i < len(toks):
            hit = None
            for n in range(min(max_len, len(toks) - i), 0, -1):
                words = toks[i:i + n]
                phrase = " ".join(words)
                suffix_lang = False
                if phrase.endswith("-language"):
                    phrase, suffix_lang = phrase[: -len("-language")], True
                nxt = toks[i + n].lower() if i + n < len(toks) else ""
                if phrase in standalone:
                    hit = (standalone[phrase], phrase, "standalone", n)
                elif phrase in contextual and (suffix_lang or nxt in context_words) and \
                        (phrase not in common_ctx or suffix_lang or nxt in ("language", "languages")):
                    hit = (contextual[phrase], phrase, "contextual", n)
                if hit:
                    break
            if hit:
                code, name, rule, n = hit
                if code not in seen:
                    seen.add(code)
                    out.append((pid, code, name, rule))
                i += n
            else:
                i += 1
    tmp = root / "data" / "raw" / "paper_language_candidate.csv"
    with open(tmp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["paper_id", "language", "name", "rule"])
        w.writerows(out)
    con.execute(f"create or replace table paper_language_candidate as select * from read_csv('{tmp}', header=true, all_varchar=true)")

    # Keyword flag: does the paper look like language-model or dataset work at all?
    con.execute(r"""
        create or replace table paper_scope as
        select paper_id,
               regexp_matches(coalesce(title,'') || ' ' || coalesce(abstract,''),
                 '(?i)\b(language models?|LLMs?|BERT|RoBERTa|XLM|mBERT|mT5|T5|GPT|LLaMA|Llama|Mistral|Qwen|Gemma|transformer|pre-?train|fine-?tun|instruction[- ]tun|prompt|in-context|benchmark|dataset|corpus|corpora)\b')
                 as lm_or_data_keyword
        from papers
    """)

    proc = root / "data" / "processed"
    con.execute(f"""
        copy (
          select l.map_language as language, any_value(l.name) filter (where l.code = l.map_language) as language_name,
                 count(distinct c.paper_id) as papers_any,
                 count(distinct c.paper_id) filter (where s.lm_or_data_keyword) as papers_lm_or_data
          from paper_language_candidate c
          join dim_language l on l.code = c.language
          join paper_scope s using (paper_id)
          group by 1 order by papers_lm_or_data desc
        ) to '{proc / 'draft_counts_by_language.csv'}' (header)
    """)
    con.execute(f"""
        copy (
          select k.country, k.country_name, k.state_language, k.language_name,
                 count(distinct c.paper_id) filter (where s.lm_or_data_keyword) as papers_lm_or_data
          from dim_country k
          left join dim_language l on l.map_language = k.state_language
          left join paper_language_candidate c on c.language = l.code
          left join paper_scope s using (paper_id)
          group by all order by papers_lm_or_data desc
        ) to '{proc / 'draft_counts_by_country.csv'}' (header)
    """)
    n = con.execute("select count(*), count(distinct paper_id), count(distinct language) from paper_language_candidate").fetchone()
    print(f"{len(standalone)} standalone names, {len(contextual)} contextual names; "
          f"{n[0]} candidates in {n[1]} papers, {n[2]} languages", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:4])
