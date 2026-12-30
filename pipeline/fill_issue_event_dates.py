"""Last steps for papers that still only have a year.

Usage: python pipeline/fill_issue_event_dates.py <duckdb file> <event_dates.csv>

1. A month named in the volume title ("Computational Linguistics, Volume 46, Issue 1 - March 2020")
   -> date_type = 'proceedings_month'
2. Event dates listed in data/reference/event_dates.csv (with their source) -> date_type = 'event',
   pub_date = first day of the event
"""
import sys

import duckdb

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def main(db, events):
    con = duckdb.connect(db)
    n1 = 0
    for pid, year, booktitle in con.execute("select paper_id, year, booktitle from papers where date_type = 'year_only'").fetchall():
        bt = (booktitle or "").lower()
        for i, m in enumerate(MONTHS):
            if f"{m} {year}" in bt:
                con.execute("update papers set month = ?, pub_date = make_date(?, ?, 1), date_type = 'proceedings_month' where paper_id = ?",
                            [i + 1, year, i + 1, pid])
                n1 += 1
                break
    n2 = con.execute(f"""
        update papers p set pub_date = e.event_start::date, month = month(e.event_start::date), date_type = 'event'
        from read_csv('{events}', header=true) e
        where p.date_type = 'year_only' and starts_with(p.paper_id, e.volume_prefix)
    """).fetchone()[0]
    left = con.execute("select count(*) from papers where date_type = 'year_only'").fetchone()[0]
    print(f"{n1} dated from the volume title, {n2} from event dates, {left} still year only", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
