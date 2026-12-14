"""Scores a trial the way MÖBIUS does: light beams under the holes and a tag reader decide, and the robot can't report its own success.

The names match docs/api.md. The simulation has no belts that move and no readers that fail, so it never returns `wrong_object`,
`unconfirmed` or `void`.
"""
import math

import numpy as np

OUTCOMES = ("success", "wrong_hole", "missed", "timeout", "gave_up", "stuck")
GATES = ("hole_right", "hole_middle", "hole_left")      # in order of Y. The robot faces +X, so +Y is on its left.
BEAM = 0.010                                            # the beams' distance under the plate's lowest point
NEAR = 0.026                                            # a part belongs to a hole when its middle is this close to the hole's axis
BOARD = 0.050                                           # a part this low has left the belt and passed no hole
ENTERED = 0.001                                         # a part has found its way in when it is this far past the underside of the maze's pin
SETTLE_S = 2.0                                          # docs/api.md: how long a closing trial waits for a part that is still falling


def takes(hole, part):
    """Whether a part belongs in this hole. A maze plate's holes take more than one part."""
    return part == hole["accepts"] or part in hole["accepts"] and not isinstance(hole["accepts"], str)


class Judge:
    """Watches one part during one trial."""

    def __init__(self, holes, height, part, size, hole=None):
        """holes come from the plate's meta.yaml, height is the plate's underside above the board, and size is the part's
        (length, radius round its axis), in metres. hole names the hole to use, if more than one takes the part."""
        order = sorted(holes, key=lambda h: h["top"][1])
        self.gates = {g: h for g, h in zip(GATES, order)}
        self.part, self.size, self.height = part, size, height
        self.target = next(g for g, h in self.gates.items() if takes(h, part) and hole in (None, h["name"]))
        self.maze = "pin" in self.gates[self.target]       # a part in a maze has one more step: it has to find the way in
        self.beam = height + min(h["top"][2] - h["depth"] for h in holes) - BEAM
        self.blocked, self.outcome, self.events = {}, None, []
        self.picked, self.entered, self.closed = False, False, None      # whether the robot has lifted the part and brought it into the maze, and when the trial began to close

    def reach(self, pos, axis):
        """The part's lowest and highest points."""
        length, radius = self.size
        up = min(1.0, abs(float(axis[2])))
        r = length / 2 * up + radius * math.sqrt(1 - up * up)
        return pos[2] - r, pos[2] + r

    def over(self, pos):
        for g, h in self.gates.items():
            if math.hypot(pos[0] - h["top"][0], pos[1] - h["top"][1]) < NEAR:
                return g
        return None

    def see(self, t, pos, axis):
        """Takes the part's place at time t. Returns the outcome when the trial is decided, or None."""
        if self.outcome:
            return self.outcome
        low, high = self.reach(np.asarray(pos), axis)
        g = self.over(pos)
        bottom = pos[2] - self.size[0] / 2 * abs(float(axis[2]))       # the middle of its underside, so a part that only tips on the pin doesn't count
        if self.maze and g == self.target and bottom < self.height + self.gates[g]["pin"]["height"] - self.gates[g]["pin"]["radius"] - ENTERED:
            self.entered = True
        if g and low < self.beam and g not in self.blocked:
            self.blocked[g] = t
        for g, since in self.blocked.items():
            if high < self.beam:
                self.events += [dict(time=round(t, 4), kind="gate", data=dict(gate=g, side="front", blocked_ms=round(1000 * (t - since)))),
                                dict(time=round(t, 4), kind="tag", data=dict(reader="chute", side="front", object=self.part))]
                return self.end(t, "success" if g == self.target else "wrong_hole", g)
        if not self.blocked and low < BOARD:
            return self.end(t, "missed")
        return None

    def close(self, t, pos, axis, held, why):
        """Ends a trial that no beam decided. why is `timeout`, `done` or `gave_up`."""
        if self.outcome:
            return self.outcome
        g = self.over(pos)
        inside = g and not held and self.reach(np.asarray(pos), axis)[0] < self.height + self.gates[g]["top"][2] - 0.005
        if why == "gave_up":
            return self.end(t, "gave_up")
        if inside:
            return self.end(t, "stuck", g)
        return self.end(t, "timeout" if why == "timeout" else "missed")

    def end(self, t, outcome, gate=None):
        """The steps are the task's own, in its entry.toml: pick the part, find the way into the maze if there is one, and bring it through its hole."""
        self.outcome = outcome
        steps = 3 if self.maze else 2
        done = steps if outcome == "success" else int(self.picked) + int(self.picked and self.entered)
        self.events.append(dict(time=round(t, 4), kind="trial_ended", data=dict(outcome=outcome, duration_s=round(t if self.closed is None else self.closed, 2), hole=gate, object=self.part, steps_done=done, steps=steps)))
        return outcome
