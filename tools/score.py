"""Work out a run's score from its log. Nobody types in a score.

    uv run --python 3.12 python tools/score.py results/<run>

A run is a folder with experiment.toml, experiment.lock and log.jsonl. The log has one event on each line, as docs/api.md says.
"""
import json
import math
import statistics
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import experiment  # noqa: E402

OUTCOMES = ("success", "wrong_hole", "wrong_object", "missed", "timeout", "gave_up", "stuck", "unconfirmed", "void")


def wilson(k, n, z=1.96):
    """The 95% range of a rate, which stays between 0 and 1. It also holds for an average of shares, where it is a little wide."""
    if not n:
        return [0.0, 1.0]
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def score(events):
    """The numbers of one run. A void trial doesn't count, and an unconfirmed one isn't a success until a person has checked its video."""
    ends = [e["data"] for e in events if e["kind"] == "trial_ended"]
    odd = {d["outcome"] for d in ends} - set(OUTCOMES)
    if odd:
        raise ValueError(f"unknown outcomes: {', '.join(sorted(odd))}")
    counted = [d for d in ends if d["outcome"] != "void"]
    won = [d for d in counted if d["outcome"] == "success"]
    share = [1.0 if d["outcome"] == "success" else d["steps_done"] / d["steps"] if d.get("steps") and "steps_done" in d else None for d in counted]
    whole = bool(share) and None not in share
    times = [d["duration_s"] for d in won if "duration_s" in d]
    return dict(trials=len(counted), successes=len(won), finished=len(won) / len(counted) if counted else 0.0, range95=wilson(len(won), len(counted)), progress=sum(share) / len(share) if whole else None,
                progress95=wilson(sum(share), len(share)) if whole else None,
                median_time_s=statistics.median(times) if times else None, unconfirmed=sum(d["outcome"] == "unconfirmed" for d in counted), void=len(ends) - len(counted),
                outcomes={o: n for o in OUTCOMES if (n := sum(d["outcome"] == o for d in ends))})


def entry(folder):
    """(what is wrong, the scoreboard's row) for one run."""
    folder, bad = Path(folder), []
    bad += [f"{f} is missing" for f in ("experiment.toml", "experiment.lock", "log.jsonl") if not (folder / f).exists()]
    if bad:
        return bad, None
    lock = json.loads((folder / "experiment.lock").read_text())
    wrong, _, now = experiment.check(folder)
    if wrong:
        return wrong, None
    if lock["file_sha256"] != now["file_sha256"]:
        bad.append("experiment.toml changed after the run was locked")
    if experiment.code(lock["test"]) != lock["test_code"]:
        bad.append("experiment.lock was changed by hand")
    s = score([json.loads(x) for x in (folder / "log.jsonl").read_text().splitlines() if x.strip()])
    if s["trials"] < lock["test"]["trials"]:
        bad.append(f"the run has {s['trials']} trials, and the test needs {lock['test']['trials']}")
    proof = dict(level="reported")
    if (folder / "proof.toml").exists():
        proof = tomllib.loads((folder / "proof.toml").read_text())
        if proof.get("level") not in ("checked", "repeated") or not proof.get("by") or not proof.get("link"):
            bad.append("proof.toml needs level, checked or repeated, with by and link")
    r = lock["robot"]
    return bad, dict(id=folder.name, test=lock["test_code"], runs_on=lock["runs_on"], by=lock["by"], robot=r["name"], policy=r["policy"], version=r["version"], trained_on_this_test=r.get("trained_on_this_test"), same_designs=lock["test"] == now["test"], proof=proof, **s)


def places(rows):
    """Put the rows in order and give each one a place. Robots share a place unless their 95% ranges are apart."""
    best = lambda r: (r["progress"], r["progress95"]) if r["progress"] is not None else (r["finished"], r["range95"])
    for r in rows:
        r["place"] = 1 + sum(best(o)[1][0] > best(r)[1][1] for o in rows if (o["test"], o["runs_on"]) == (r["test"], r["runs_on"]))
    return sorted(rows, key=lambda r: (r["place"], -best(r)[0], -r["finished"], r["id"]))


def main():
    bad, row = entry(sys.argv[1])
    for x in bad:
        print("WRONG |", x)
    if row:
        print(json.dumps(row, indent=1))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
