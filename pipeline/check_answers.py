"""Check that answer files match their batches: same paper_ids, same order, valid JSON.

Usage: python pipeline/check_answers.py <prefix> <first> <last>   e.g. nonen 41 80
Prints the batch numbers that are missing or wrong, or "ok".
"""
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
prefix, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bad = []
for i in range(first, last + 1):
    name = f"{prefix}_{i:04d}.jsonl"
    b = ROOT / "data/raw/fullrun/batches" / name
    a = ROOT / "batches/answers" / name
    try:
        want = [json.loads(l)["paper_id"] for l in open(b)]
        got = [json.loads(l)["paper_id"] for l in open(a)]
        if got != want:
            bad.append(i)
    except Exception:
        bad.append(i)
print("ok" if not bad else "bad: " + " ".join(map(str, bad)))
