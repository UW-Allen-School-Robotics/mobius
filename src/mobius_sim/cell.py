"""The robot's loop from docs/api.md, run on the simulation. The same policy loop works on both.

    cell = SimCell(yam_bench(), trials=20, seed=7)
    while trial := cell.next_trial():
        policy.reset(trial.task, trial.object)
        while trial.running:
            cell.robot.step(policy.act(cell.robot.observe()))
        print(trial.outcome)
    print(cell.score())
"""
import json
import math
from collections import defaultdict

import numpy as np

from .env import InsertionEnv


class Trial:
    def __init__(self, env, number):
        self.env, self.number = env, number
        for k, v in env.trial.items():
            setattr(self, k, v)

    @property
    def outcome(self):
        return self.env.judge.outcome if self.env.number == self.number else self._outcome

    @property
    def running(self):
        return self.outcome is None

    def done(self):
        """The robot believes it has finished. MÖBIUS closes the trial and scores it."""
        return self.env.close_trial("done")

    def give_up(self, reason=""):
        self.env.judge.events.append(dict(time=round(self.env.time, 4), kind="note", data=dict(gave_up=reason)))
        return self.env.close_trial("gave_up")


class SimRobot:
    def __init__(self, env):
        self.env, self.last = env, None

    def observe(self):
        return self.last

    def step(self, action):
        self.last, *_ = self.env.step(action)


def range95(k, n):
    """Wilson's 95% interval for k successes in n trials."""
    if not n:
        return [0.0, 1.0]
    z, p = 1.96, k / n
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(max(0.0, (mid - half) / (1 + z * z / n)), 3), round(min(1.0, (mid + half) / (1 + z * z / n)), 3)]


class SimCell:
    """A run of trials. Trial n of a seed always starts the same way."""

    def __init__(self, robot, trials=10, seed=0, log=None, **env):
        self.env = InsertionEnv(robot, **env)
        self.trials, self.seed, self.log = trials, seed, log
        self.robot, self.now, self.results = SimRobot(self.env), None, []

    def next_trial(self):
        self._finish()
        n = len(self.results) + 1
        if n > self.trials:
            self.now = None
            return None
        self.env.number = n
        self.robot.last, _ = self.env.reset(seed=int(np.random.SeedSequence([self.seed, n]).generate_state(1)[0]))
        self.now = Trial(self.env, n)
        return self.now

    def _finish(self):
        t = self.now
        if t is None or len(self.results) >= t.number:
            return
        if t.running:
            t.give_up("the next trial was asked for")
        t._outcome = t.outcome
        self.results.append(dict(trial=t.number, object=t.object, task=t.task, outcome=t.outcome, duration_s=self.env.judge.events[-1]["data"]["duration_s"]))
        if self.log:
            with open(self.log, "a") as f:
                for e in self.env.judge.events:
                    f.write(json.dumps(dict(trial=t.number, **e)) + "\n")

    def score(self):
        self._finish()
        n, k = len(self.results), sum(r["outcome"] == "success" for r in self.results)
        by, outcomes = defaultdict(lambda: dict(trials=0, successes=0)), defaultdict(int)
        for r in self.results:
            by[r["object"]]["trials"] += 1
            by[r["object"]]["successes"] += r["outcome"] == "success"
            outcomes[r["outcome"]] += 1
        return dict(trials=n, successes=k, rate=round(k / n, 3) if n else None, range95=range95(k, n), by_object=dict(by), outcomes=dict(outcomes),
                    median_time_s=float(np.median([r["duration_s"] for r in self.results])) if n else None)
