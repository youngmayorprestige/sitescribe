"""Score extraction against expected keywords: python -m eval.run"""
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
import core

def score(report, expected):
    hits = total = 0
    for field, words in expected.items():
        got = " ".join(report[field]) if field in core.LISTS else report[field]
        for word in words:
            total += 1
            hits += word.lower() in got.lower()
    return hits, total

if __name__ == "__main__":
    hits = total = 0
    path = Path(__file__).with_name("samples.jsonl")
    for i, row in enumerate(path.read_text().splitlines(), 1):
        case = json.loads(row)
        h, t = score(core.extract(case["notes"]), case["expected"])
        print(f"sample {i}: {h}/{t}")
        hits, total = hits + h, total + t
    print(f"{core.model_name()}: {hits}/{total} keywords found ({hits/total:.0%})")
