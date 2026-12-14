"""Score a trained LeRobot policy in simulation, through the API's trial loop.

    export MOBIUS_YAM_XML=<a MuJoCo file of the YAM>
    python tools/eval_policy.py <checkpoint>/pretrained_model <run folder> --trials 100

The run folder needs an experiment.toml, and an experiment.lock from tools/experiment.py. This writes log.jsonl beside them, and tools/score.py reads it.
The trials come from the experiment's own seed and the objects are drawn at random from it. It needs lerobot, mujoco, gymnasium and asset_manager.
"""
import argparse
import json
import time
import tomllib
from pathlib import Path

import numpy as np
import torch

from mobius_sim import SimCell, yam_bench


class LeRobotPolicy:
    """Turns the environment's observations into a policy's, and its answers into actions."""

    def __init__(self, path, device):
        from lerobot.configs.policies import PreTrainedConfig
        from lerobot.policies.factory import get_policy_class, make_pre_post_processors
        config = PreTrainedConfig.from_pretrained(path)
        config.device = device
        self.policy = get_policy_class(config.type).from_pretrained(path, config=config).to(device).eval()
        self.before, self.after = make_pre_post_processors(config, pretrained_path=path, preprocessor_overrides={"device_processor": {"device": device}})
        self.device, self.images = torch.device(device), [k for k in config.input_features if "image" in k]

    def reset(self, instruction):
        self.instruction = instruction
        self.policy.reset()

    def act(self, seen):
        from lerobot.policies.utils import prepare_observation_for_inference
        got = {"observation.state": seen["agent_pos"], **{k: seen["pixels"][k.rsplit(".", 1)[1]] for k in self.images}}
        with torch.inference_mode():
            x = self.before(prepare_observation_for_inference(got, self.device, self.instruction))
            return self.after(self.policy.select_action(x)).squeeze(0).float().cpu().numpy()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("checkpoint", type=Path)
    a.add_argument("run", type=Path)
    a.add_argument("--trials", type=int, help="fewer trials than the experiment asks for, to try things out")
    a.add_argument("--device", default="mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu")
    a.add_argument("--frames", type=Path, help="a folder for two pictures a second of the first trials")
    a.add_argument("--filmed", type=int, default=6, help="how many trials to keep pictures of")
    a = a.parse_args()
    experiment = tomllib.loads((a.run / "experiment.toml").read_text())
    test = experiment["test"]
    log = a.run / "log.jsonl"
    if log.exists():
        raise SystemExit(f"{log} already exists. Use a new run folder.")
    if experiment["runs_on"] != "sim":
        raise SystemExit('This experiment doesn\'t say runs_on = "sim".')
    policy = LeRobotPolicy(a.checkpoint, a.device)
    cell = SimCell(yam_bench(), trials=a.trials or test["trials"], seed=experiment["seed"], log=log, plate=test["quadrants"][0], time_limit_s=test["time_limit_s"], may_use=tuple(test["may_use"]))
    began = time.time()
    while trial := cell.next_trial():
        policy.reset(trial.instruction)
        n = 0
        while trial.running:
            if a.frames and trial.number <= a.filmed and n % 15 == 0:
                from PIL import Image
                a.frames.mkdir(parents=True, exist_ok=True)
                Image.fromarray(cell.env.render()).save(a.frames / f"trial{trial.number:03d}-{n // 15:03d}.png")
            cell.robot.step(np.asarray(policy.act(cell.robot.observe()), np.float32))
            n += 1
        print(f"trial {trial.number}: {trial.object:14} {trial.outcome:10} after {cell.env.time:4.1f} s  ({time.time() - began:.0f} s so far)", flush=True)
    print(json.dumps(cell.score(), indent=1))


if __name__ == "__main__":
    main()
