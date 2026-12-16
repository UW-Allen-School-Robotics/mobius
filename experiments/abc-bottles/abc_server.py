"""Serve ABC's policy to run_trials.py, on this computer only. Run it inside ABC's own repository and environment, on a GPU with 9 GB free.

    uv run --python 3.12 python <this file> cache/abc_dit_xl_200k_model.pt --port 6001
"""
import argparse
import time
from multiprocessing.connection import Listener

import numpy as np
from abc_minimal.config import SimEvalConfig
from abc_minimal.policy import DiTInferencePolicy

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("checkpoint")
p.add_argument("--port", type=int, default=6001)
o = p.parse_args()
config = SimEvalConfig(checkpoint=o.checkpoint, prompt="sim throw plastic bottles in bin", camera_height=168, camera_width=224)
policy = DiTInferencePolicy(o.checkpoint, config, "cuda:0", model_config=config.model)
m = policy.model_config
print("ready", flush=True)
with Listener(("127.0.0.1", o.port), authkey=b"mobius") as server:
    while True:
        with server.accept() as link:
            while True:
                try:
                    ask = link.recv()
                except EOFError:
                    break
                noise = np.random.default_rng(ask["seed"]).standard_normal((m.chunk_length, m.action_dim), dtype=np.float32)
                began = time.perf_counter()
                actions = policy.infer(ask["obs"], noise=noise, action_prefix=ask["action_prefix"], prefix_length=ask["prefix_length"])
                link.send(dict(actions=actions, seconds=time.perf_counter() - began))
