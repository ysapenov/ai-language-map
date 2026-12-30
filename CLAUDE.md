# Working on this repository

This project is built step by step by Claude sessions, as credits allow. Each session should leave the repository in a state the next session can pick up.

- Read `docs/status.md` first; update it at the end of every session (what was done, what is next).
- Follow the inclusion rule, categories and country rule in `docs/methodology.md`. Change them only when the owner asks.
- Push straight to `main` (the owner's choice). Keep commits small and described.
- There is no API key. Language tagging is done by Claude inside sessions: scripts write batches of titles and abstracts to `batches/`, the session answers them as JSONL, and a script validates and loads the answers.
- Use the names in `docs/methodology.md` and the star schema in `pipeline/build_model.py`; `fact_paper_language` is the only fact table.
- Never commit downloaded PDFs or full texts; keep raw downloads in `data/raw/` (ignored). Commit only metadata, tags and aggregates.
- Code under MIT, produced data under CC BY 4.0.
