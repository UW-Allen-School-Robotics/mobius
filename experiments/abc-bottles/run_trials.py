"""Run ABC's policy on the bottles task, one seed at a time, and write one line for each trial.

    MUJOCO_GL=egl uv run --python 3.12 --group dev python experiments/abc-bottles/run_trials.py --assets <task_water_bottles> --first 2026 --count 40 --out trials.jsonl

abc_server.py has to be running first. The loop copies ABC's own evaluation (abc_minimal/batched_eval.py at its defaults): three pictures of 224 x 168,
15 actions from each chunk, and real-time chunking. Four actions before a chunk ends, the policy sees the scene and gets the four actions that are still
to run, and it plans the next chunk from there. A trial ends when every bottle is in the bin, or after 236 chunks, which is 118 seconds.
"""
import argparse
import json
import time
from multiprocessing.connection import Client

import numpy as np

from mobius_sim.yam_cell import FIXED_BIN, BottlesScene

PROMPT = "sim throw plastic bottles in bin"     # the words that the checkpoint trained under
CHUNK, EXECUTE, LEAD, CHUNKS = 30, 15, 4, 236


def trial(scene, seed, ask):
    """One trial, as one line of the log."""
    began = time.time()
    scene.reset(seed)
    if not scene.setup():
        return dict(seed=seed, outcome="setup_failed", bottles=scene.count, placed=len(scene.placed))
    start, home = scene.d.time, scene.state()
    moved, most, done, infer, near = np.zeros(14), 0, False, [], dict(highest_mm=0)
    actions, seconds = ask(scene.observation(PROMPT), None, 1000 * seed)
    infer.append(seconds)
    for chunk in range(CHUNKS):
        ran = actions[:EXECUTE]
        for i, action in enumerate(ran):
            if i == EXECUTE - LEAD:
                seen, prefix = scene.observation(PROMPT), np.zeros((CHUNK, 14), np.float32)
                prefix[:LEAD] = ran[EXECUTE - LEAD:]
            scene.step(action)
            if i % 3 == 0:
                top, gaps = scene.reach()
                near["highest_mm"] = max(near["highest_mm"], round(1000 * top))
                for part, gap in gaps.items():
                    near[part] = min(near.get(part, 9999), round(1000 * gap))
            moved, most = np.maximum(moved, np.abs(scene.state() - home)), max(most, scene.in_bin())
            done = scene.in_bin() == scene.count
            if done:
                break
        if done or chunk + 1 == CHUNKS:
            break
        actions, seconds = ask(seen, prefix, 1000 * seed + chunk + 1)
        infer.append(seconds)
    return dict(seed=seed, outcome="success" if done else "timeout", bottles=scene.count, in_bin=scene.in_bin(), most_in_bin=most, progress=round(most / scene.count, 2),
                sim_s=round(scene.d.time - start, 1), chunks=chunk + 1, infer_s=round(float(np.mean(infer)), 3), wall_s=round(time.time() - began),
                moved_rad=np.round(moved, 2).tolist(), prompt=PROMPT, bin=[round(float(v), 3) for v in scene.d.qpos[scene.binadr:scene.binadr + 2]],
                bin_scale=round(scene.bin_scale, 2), **near)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--assets", required=True, help="ABC's abc_sim/models/assets/task_water_bottles folder")
    p.add_argument("--out", required=True)
    p.add_argument("--first", type=int, default=2026)
    p.add_argument("--count", type=int, default=40)
    p.add_argument("--random-bin", action="store_true", help="put the bin at ABC's random places, not at the fixed one")
    p.add_argument("--port", type=int, default=6001)
    o = p.parse_args()
    link = Client(("127.0.0.1", o.port), authkey=b"mobius")

    def ask(observation, prefix, seed):
        link.send(dict(obs=observation, seed=seed, action_prefix=prefix, prefix_length=0 if prefix is None else LEAD))
        got = link.recv()
        actions = np.asarray(got["actions"], np.float32)
        return (actions if prefix is None else actions[LEAD:]), got["seconds"]

    scene = BottlesScene(o.assets, bin_at=None if o.random_bin else FIXED_BIN)
    with open(o.out, "a") as out:
        for seed in range(o.first, o.first + o.count):
            row = trial(scene, seed, ask)
            print(json.dumps(row), file=out, flush=True)
            print(row["seed"], row["outcome"], f"{row.get('in_bin', 0)} of {row['bottles']}", flush=True)


if __name__ == "__main__":
    main()
