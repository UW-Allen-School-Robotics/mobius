"""Open MÖBIUS Mini in MuJoCo's viewer, at its start:  python -m mobius_sim.mini"""
import mujoco.viewer

from . import mini_scene

mujoco.viewer.launch(*mini_scene())
