"""Run the scripted policy through the API's trial loop, and print the score.

    MOBIUS_YAM_XML=<a MuJoCo file of the YAM> uv run --python 3.12 --group dev python tools/run_scripted.py --trials 6
"""
import argparse
import json
import time
from pathlib import Path

from mobius_sim import SimCell, yam_bench
from mobius_sim.scripted import ScriptedInsert


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trials", type=int, default=6)
    a.add_argument("--seed", type=int, default=0)
    a.add_argument("--object")
    a.add_argument("--plate", default="fmb-quadrant")
    a.add_argument("--log", help="a file for every event, one on each line")
    a.add_argument("--frames", type=Path, help="a folder for one picture a second")
    a = a.parse_args()
    cell = SimCell(yam_bench(), trials=a.trials, seed=a.seed, log=a.log, object=a.object, plate=a.plate, cameras=False)
    policy = ScriptedInsert(cell.env)
    while trial := cell.next_trial():
        began, n = time.time(), 0
        policy.reset(trial.task, trial.object)
        while trial.running:
            if a.frames and n % 30 == 0:
                from PIL import Image
                a.frames.mkdir(parents=True, exist_ok=True)
                Image.fromarray(cell.env.render()).save(a.frames / f"trial{trial.number}-{n // 30:02d}.png")
            cell.robot.step(policy.act(cell.robot.observe()))
            n += 1
        print(f"trial {trial.number}: {trial.object:14} {trial.outcome:10} after {cell.env.time:.1f} s, computed in {time.time() - began:.1f} s", flush=True)
    print(json.dumps(cell.score(), indent=1))


if __name__ == "__main__":
    main()
