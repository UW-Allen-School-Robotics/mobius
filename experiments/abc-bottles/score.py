"""Score a file of trials. Every seed counts, including the ones where the scripted setup failed.

    python experiments/abc-bottles/score.py experiments/abc-bottles/trials.jsonl
"""
import json
import math
import sys


def wilson(k, n, z=1.96):
    """The 95% range of a rate, by Wilson's method."""
    p = k / n
    middle, half = (p + z * z / 2 / n) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return middle - half, middle + half


def score(path):
    rows = [json.loads(line) for line in open(path)]
    ran = [r for r in rows if r["outcome"] != "setup_failed"]
    return dict(trials=len(rows), successes=sum(r["outcome"] == "success" for r in rows), setup_failed=len(rows) - len(ran),
                bottles_in=sum(r["in_bin"] for r in ran), bottles=sum(r["bottles"] for r in ran))


if __name__ == "__main__":
    s = score(sys.argv[1])
    low, high = wilson(s["successes"], s["trials"])
    print(f"{s['successes']} of {s['trials']} trials ({low:.0%} to {high:.0%}). The setup failed in {s['setup_failed']}. {s['bottles_in']} of {s['bottles']} bottles went in.")
