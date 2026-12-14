"""MÖBIUS in simulation: episode environments that use the same trials, events and outcomes as docs/api.md.

    import gymnasium as gym
    import mobius_sim
    env = gym.make("mobius/fmb-insertion-v0", robot=mobius_sim.yam(), object="hexagon-peg")
"""
import gymnasium as gym

from .cell import SimCell
from .env import InsertionEnv
from .robots import Robot, yam
from .scoring import OUTCOMES, Judge

__all__ = ["InsertionEnv", "Judge", "OUTCOMES", "Robot", "SimCell", "yam"]

gym.register("mobius/fmb-insertion-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="fmb-quadrant"))
gym.register("mobius/drop-through-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="shapes-quadrant"))
gym.register("mobius/maze-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="maze-quadrant"))
