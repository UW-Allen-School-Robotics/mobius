"""Print the table in the README from the results.

    python experiments/abc-other-tasks/score.py
"""
import json
import math
from pathlib import Path

TASKS = ["turn_mug_right_side_up", "load_plates_into_dish_rack", "sweep_away_paper_scraps_from_table", "hang_mug_on_mug_rack"]


def wilson(k, n, z=1.96):
    """The 95% range of a rate, by Wilson's method."""
    p = k / n
    middle, half = (p + z * z / 2 / n) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return middle - half, middle + half


def score(where, task):
    rows = [json.loads(x) for x in (Path(__file__).parent / "results" / Path(task).parent / f"{where}_{Path(task).name}.jsonl").read_text().splitlines()]
    return sum(r["success"] for r in rows), len(rows)


if __name__ == "__main__":
    for task in TASKS + ["strict/hang_mug_on_mug_rack"]:
        print(task.ljust(36), "   ".join("{}: {} of {} ({:.0%} to {:.0%})".format(w, *score(w, task), *wilson(*score(w, task))) for w in ("abc", "mobius")))
