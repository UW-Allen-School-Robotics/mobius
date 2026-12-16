"""Run ABC's own evaluation in small batches, one fresh process each, until every seed has one result.

    python fill.py --home <ABC's repository> --mobius <the changed copy> --out <folder> --gpu 0 abc:turn_mug_right_side_up mobius:turn_mug_right_side_up

ABC's simulator keeps GPU memory from each trial, so twenty trials in one process can run out of an 11 GB card.
A seed keeps its first finished result. Nothing runs again because it failed the task. Only seeds that a crash cut off run again.
MÖBIUS gets 40 trials, or 20 when ABC scores 5 of 20 or less in its own scene. So run the abc: job of a task first.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

PROMPT = {"turn_mug_right_side_up": "sim turn mug right side up", "load_plates_into_dish_rack": "sim load plates into tabletop dish rack",
          "sweep_away_paper_scraps_from_table": "sim sweep away paper scraps from the table", "hang_mug_on_mug_rack": "sim hang the mug on the mug rack"}
FIRST, BATCH = {"abc": 20260511, "mobius": 2026}, 5                # ABC's own default seed, and ours
LINE = re.compile(r"world=(\d+) done success=(True|False) .*?reward=([\d.]+) steps=(\d+)")


def parse(log, first):
    """The finished trials in one log, by the seed that was asked for. ABC's code swaps in another seed when a scene can't be placed, and `resampled` says so."""
    text = log.read_text(errors="replace")
    again = {int(w) for w in re.findall(r"world=(\d+) unplaceable seed", text)}
    return {first + int(w): dict(seed=first + int(w), success=s == "True", reward=float(r), steps=int(n), resampled=int(w) in again) for w, s, r, n in LINE.findall(text)}


def done(a, where, task):
    """Every seed that has a result, and the first one it got."""
    out = {}
    for p in sorted((a.out / "logs" / where / task).glob("*.log"), key=lambda p: p.stat().st_mtime):
        for seed, row in parse(p, int(p.stem.split("_")[0])).items():
            out.setdefault(seed, row)
    return out


def run(a, where, task, first, count):
    repo = (a.home if where == "abc" else a.mobius).resolve()
    log = a.out / "logs" / where / task / f"{first}_{int(time.time())}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ | dict(CUDA_VISIBLE_DEVICES=a.gpu, MUJOCO_GL="egl", MUJOCO_EGL_DEVICE_ID=a.gpu)
    if where == "mobius":
        env["MOBIUS_STATES"] = str((a.out / "end-states" / task).resolve())
    with log.open("w") as f:
        subprocess.run([str(a.home.resolve() / ".venv/bin/python"), "eval_policy.py", "--checkpoint", "cache/abc_dit_xl_200k_model.pt", "--task", task, "--prompt", PROMPT[task],
                        "--num-worlds", str(count), "--seed", str(first), "--policy-seed", str(first - FIRST[where]), "--no-fast-inference", "--save-video",
                        "--video-every-n-actions", "4", "--output-dir", str((a.out / "videos" / f"{where}_{task}_{log.stem}").resolve())],
                       cwd=repo, env=env, stdout=f, stderr=subprocess.STDOUT)
    return len(parse(log, first))


def job(a, where, task):
    count = 20
    if where == "mobius":
        home = done(a, "abc", task)
        if len(home) < 20:
            sys.exit(f"{task}: ABC's own scene has {len(home)} of 20 results. Run abc:{task} first.")
        count = 20 if sum(r["success"] for r in home.values()) <= 5 else 40
    seeds, size, empty = range(FIRST[where], FIRST[where] + count), BATCH, 0
    while todo := [s for s in seeds if s not in done(a, where, task)]:
        n = 1
        while n < size and todo[0] + n in todo:
            n += 1
        if run(a, where, task, todo[0], n):
            empty = 0
        else:
            size, empty = 1, empty + 1
            if empty == 3:
                sys.exit(f"{where}:{task}: seed {todo[0]} crashed three times, so this stops.")
    rows = done(a, where, task)
    (a.out / f"{where}_{task}.jsonl").write_text("".join(json.dumps(rows[s]) + "\n" for s in seeds))
    print(f"{where}:{task}: {sum(rows[s]['success'] for s in seeds)} of {count}", flush=True)


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("--home", type=Path, required=True)
    q.add_argument("--mobius", type=Path, required=True)
    q.add_argument("--out", type=Path, required=True)
    q.add_argument("--gpu", default="0")
    q.add_argument("jobs", nargs="+", metavar="abc:TASK or mobius:TASK")
    a = q.parse_args()
    for j in a.jobs:
        where, _, task = j.partition(":")
        if where not in FIRST or task not in PROMPT:
            q.error(f"{j!r} isn't a job. Use abc: or mobius:, and one of {', '.join(PROMPT)}")
        job(a, where, task)
