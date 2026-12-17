"""MÖBIUS in simulation: episode environments that use the same trials, events and outcomes as docs/api.md.

    import gymnasium as gym
    import mobius_sim
    env = gym.make("mobius/fmb-insertion-v0", robot=mobius_sim.yam(), object="hexagon-peg")
"""
import gymnasium as gym

from .cell import SimCell
from .env import AbcObservation, InsertionEnv, TwoArmEnv
from .mini import mini_scene, mini_spec
from .robots import Robot, yam
from .scoring import OUTCOMES, Judge
from .yam_cell import BottlesScene

__all__ = ["AbcObservation", "BottlesScene", "InsertionEnv", "Judge", "OUTCOMES", "Robot", "SimCell", "TwoArmEnv", "mini_scene", "mini_spec", "yam"]

gym.register("mobius/fmb-insertion-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="fmb-quadrant"))
gym.register("mobius/drop-through-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="shapes-quadrant"))
gym.register("mobius/maze-v0", entry_point="mobius_sim.env:InsertionEnv", kwargs=dict(plate="maze-quadrant"))
gym.register("mobius/fmb-insertion-two-arms-v0", entry_point="mobius_sim.env:TwoArmEnv", kwargs=dict(plate="fmb-quadrant"))
gym.register("mobius/drop-through-two-arms-v0", entry_point="mobius_sim.env:TwoArmEnv", kwargs=dict(plate="shapes-quadrant"))
gym.register("mobius/maze-two-arms-v0", entry_point="mobius_sim.env:TwoArmEnv", kwargs=dict(plate="maze-quadrant"))
