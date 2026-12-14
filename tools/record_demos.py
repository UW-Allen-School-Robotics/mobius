"""Record scripted demonstrations of an insertion task, as a LeRobot dataset on this computer. It uploads nothing.

    uv run --python 3.12 --group dev --with "lerobot[dataset]==0.7.1" python tools/record_demos.py <new folder> --each 50
    uv run --python 3.12 --group dev --with "lerobot[dataset]==0.7.1" python tools/record_demos.py <new folder> --recoveries --count rectangle-peg=70
    uv run --python 3.12 --group dev --with "lerobot[dataset]==0.7.1" python tools/record_demos.py <folder> --check

Each frame holds what the robot saw and then did: both cameras, `observation.state` and `action`. Only successful trials are kept.
The starts come from their own seeds, so no demonstration repeats a trial that you evaluate on with a seed under a million.
mobius.json, beside the data, lists every episode's peg and seed, and --check replays the recorded actions from them.

With --recoveries, the script first brings the held peg to a wrong place: off to a side, turned, leaning, or pressed on the plate. The
recording starts there and holds only the correction, so a policy never learns the mistake. before.npz keeps the actions that led to it.
"""
import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path

import mujoco
import numpy as np

from mobius_sim import InsertionEnv, yam
from mobius_sim.env import FPS
from mobius_sim.scripted import ScriptedRecovery, script

FIRST_SEED, FIRST_RECOVERY_SEED = 1_000_000, 2_000_000
CAMERAS = ("wrist", "overhead")


def environment(plate, **k):
    return InsertionEnv(yam(), plate=plate, may_use=("task", "camera"), **k)


def dataset_name(task, recoveries):
    return f"mobius/{task}-{'recoveries' if recoveries else 'scripted'}"


def turns(objects, a):
    """Which peg each demonstration uses, mixed evenly from the first to the last."""
    count = dict.fromkeys(objects, a.each) | dict(x.split("=") for x in a.count)
    if set(count) != set(objects):
        raise SystemExit(f"{a.plate} takes {', '.join(objects)}.")
    return [o for _, _, o in sorted(((i + 0.5) / int(n), k, o) for k, (o, n) in enumerate(count.items()) for i in range(int(n)))]


def record(a):
    from lerobot.datasets.lerobot_dataset import LeRobotDataset
    env = environment(a.plate)
    if a.recoveries and "pin" in env.holes[0]:
        raise SystemExit("The recoveries are for pegs. The maze has none yet.")
    policy = (ScriptedRecovery if a.recoveries else script)(env)
    pegs, before = turns(env.objects, a), {}
    names = [*env.robot.joints, "gripper"]
    numbers = dict(dtype="float32", shape=(len(names),), names=names)
    features = {"observation.state": numbers, "action": numbers, **{f"observation.images.{c}": dict(dtype="video", shape=(*env.image_size, 3), names=["height", "width", "channels"]) for c in CAMERAS}}
    data = LeRobotDataset.create(dataset_name(env.task, a.recoveries), fps=FPS, features=features, root=a.folder, robot_type=env.robot.name, image_writer_threads=8)
    began, seed, kept, failed = time.time(), FIRST_RECOVERY_SEED if a.recoveries else FIRST_SEED, [], []
    while len(kept) < len(pegs):
        peg = pegs[len(kept)]
        seen, info = env.reset(seed=seed, options=dict(object=peg))
        why, skipped = None, []
        try:
            policy.reset(**(dict(rng=np.random.default_rng(seed)) if a.recoveries else {}))
            while env.judge.outcome is None:
                action = policy.act()
                if a.recoveries and not policy.correcting:
                    skipped.append(action)
                    seen, *_ = env.step(action)
                    continue
                data.add_frame({"observation.state": seen["agent_pos"], "action": action, "task": env.task_description, **{f"observation.images.{c}": seen["pixels"][c] for c in CAMERAS}})
                seen, *_ = env.step(action)
            why = env.judge.outcome
        except RuntimeError as e:
            why = str(e)
        if why == "success":
            if a.recoveries:
                before[str(len(kept))] = np.array(skipped)
            kept.append(dict(episode=len(kept), object=peg, seed=seed, frames=env.steps - len(skipped), **(dict(skipped=len(skipped), mistake=policy.mistake) if a.recoveries else {})))
            data.save_episode()
        else:
            failed.append(dict(object=peg, seed=seed, why=why))
            if data.has_pending_frames():
                data.clear_episode_buffer()
        seed += 1
        if len(failed) > 10 + len(kept):
            raise SystemExit(f"Too many trials failed. The last one: {failed[-1]}")
        if len(kept) % 10 == 0 and why == "success":
            print(f"{len(kept)} kept, {len(failed)} failed, {time.time() - began:.0f} s", flush=True)
    data.finalize()
    if a.recoveries:
        np.savez_compressed(a.folder / "before.npz", **before)
    commit = subprocess.run(["git", "describe", "--always", "--dirty"], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip()
    (a.folder / "mobius.json").write_text(json.dumps(dict(plate=a.plate, recoveries=a.recoveries, policy="mobius_sim.scripted, which reads the peg's true place", commit=commit, mujoco=mujoco.__version__, robot=env.robot.name,
                                                          robot_xml_sha256=hashlib.sha256(env.robot.xml.read_bytes()).hexdigest(), episodes=kept, failed=failed), indent=1) + "\n")
    print(f"{len(kept)} demonstrations and {sum(k['frames'] for k in kept)} frames in {a.folder}. {len(failed)} trials failed and were left out.")


def check(a):
    """Loads the dataset as a trainer would, and replays the recorded actions in a fresh environment."""
    from lerobot.datasets.lerobot_dataset import LeRobotDataset
    about = json.loads((a.folder / "mobius.json").read_text())
    data = LeRobotDataset(dataset_name(InsertionEnv(yam(), plate=about["plate"], cameras=False).task, about.get("recoveries")), root=a.folder)
    table = data.hf_dataset.with_format("numpy")
    episode, action, state = (np.asarray(table[k][:]) for k in ("episode_index", "action", "observation.state"))
    assert data.num_episodes == len(about["episodes"]) and len(data) == sum(e["frames"] for e in about["episodes"])
    assert np.isfinite(action).all() and np.isfinite(state).all()
    before = np.load(a.folder / "before.npz") if about.get("recoveries") else {}

    def start(env, e):
        """The trial at the place where its recording starts."""
        seen, _ = env.reset(seed=e["seed"], options=dict(object=e["object"]))
        for x in before[str(e["episode"])] if before else ():
            seen, *_ = env.step(x)
        return seen

    env, wrong = environment(about["plate"], cameras=False), []
    for e in about["episodes"]:
        rows = np.flatnonzero(episode == e["episode"])
        start(env, e)
        for x in action[rows]:
            if env.judge.outcome is None:
                env.step(x)
        if env.judge.outcome != "success" or len(rows) != e["frames"]:
            wrong.append((e["episode"], env.judge.outcome))
    print(f"{len(about['episodes']) - len(wrong)} of {len(about['episodes'])} demonstrations succeed again when their recorded actions are replayed. {wrong or ''}")
    seeing, worst = environment(about["plate"]), 0.0
    rng = np.random.default_rng(0)
    for e in rng.choice(about["episodes"], min(6, len(about["episodes"])), replace=False):          # a decoded picture against a fresh one
        rows = np.flatnonzero(episode == e["episode"])
        seen = start(seeing, e)
        stop = int(rng.integers(0, len(rows)))
        for x in action[rows[:stop]]:
            seen, *_ = seeing.step(x)
        item = data[int(rows[stop])]
        for c in CAMERAS:
            got = item[f"observation.images.{c}"].numpy().transpose(1, 2, 0) * 255
            worst = max(worst, float(np.abs(got - seen["pixels"][c]).mean()))
        assert item["task"] == seeing.task_description
    print(f"The decoded pictures match fresh ones to {worst:.1f} of 255 on average, at worst, in {min(6, len(about['episodes']))} sampled frames.")
    if wrong or worst > 6:
        raise SystemExit(1)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("folder", type=Path)
    a.add_argument("--plate", default="fmb-quadrant")
    a.add_argument("--each", type=int, default=50, help="demonstrations of each peg")
    a.add_argument("--count", nargs="*", default=[], metavar="PEG=N", help="another number for some pegs")
    a.add_argument("--recoveries", action="store_true", help="start from a wrong place and record only the correction")
    a.add_argument("--check", action="store_true", help="check a dataset instead of recording one")
    a = a.parse_args()
    if not a.check and a.folder.exists():
        raise SystemExit(f"{a.folder} already exists. Name a new folder.")
    (check if a.check else record)(a)


if __name__ == "__main__":
    main()
