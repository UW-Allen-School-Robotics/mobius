"""MÖBIUS Mini's scene loads, its belts carry the pegs round, its arms start clear of everything and its cameras draw.

    uv run --python 3.12 --group dev pytest tests/test_mini.py
"""
import math

import mujoco
import numpy as np
import pytest
from asset_manager import AssetManager

import mobius_sim
from mobius_assets import CATALOG_DIR
from mobius_sim import mini


def ride(m, d, body, seconds):
    """How many times this body goes round the loop, in the direction of the belts."""
    way, last, b = 0.0, None, d.body(body)
    while d.time < seconds and way < 1:
        mujoco.mj_step(m, d, nstep=50)
        now = math.atan2(b.xpos[1], b.xpos[0])
        way += 0 if last is None else ((now - last + math.pi) % (2 * math.pi) - math.pi) / (2 * math.pi)
        last = now
    return way


@pytest.mark.parametrize("peg", ["hexagon-peg", "rectangle-peg"])
def test_a_peg_with_flat_sides_rides_a_lap(peg):
    m, d = mobius_sim.mini_scene(arms=False, pegs=[peg])
    assert ride(m, d, f"peg_1/{peg}", 60) >= 1


def test_the_round_peg_stays_on_the_loop():
    """It falls over at the first corner. Then it rolls in place on a belt that climbs, as docs/sim-mini.md says."""
    m, d = mobius_sim.mini_scene(arms=False, pegs=["round-peg"])
    ride(m, d, "peg_1/round-peg", 60)
    x, y, z = d.body("peg_1/round-peg").xpos
    assert 0.19 < max(abs(x), abs(y)) < 0.332 and z > 0.085


@pytest.mark.parametrize("belt", mini.BELTS)
def test_every_belt_carries_at_its_speed(belt):
    m, d = mobius_sim.mini_scene(arms=False, pegs=["rectangle-peg"])
    mini.set_belt_speed(m, 0.04)
    pos, quat = mini.belt_pose(belt, along=0.1)
    d.joint("peg_1/rectangle-peg").qpos[:] = [*(pos + [0, 0, 0.031]), *quat]
    mujoco.mj_step(m, d, nstep=500)
    start = d.body("peg_1/rectangle-peg").xpos.copy()
    mujoco.mj_step(m, d, nstep=1000)
    moved, along = d.body("peg_1/rectangle-peg").xpos - start, np.zeros(3)
    mujoco.mju_rotVecQuat(along, np.array([1.0, 0, 0]), quat)
    assert moved @ along / 2 == pytest.approx(0.04, rel=0.02)


def test_the_arms_start_clear_and_hold_still():
    m, d = mobius_sim.mini_scene(pegs=())
    start = d.qpos.copy()
    assert m.nu == 16 and d.ncon == 0
    mujoco.mj_step(m, d, nstep=1000)
    assert d.ncon == 0 and np.abs(d.qpos - start).max() < 0.005


def test_the_xml_file_is_the_same_scene():
    """scene.xml needs no Python: the belts run from the first step, and its keyframe is the start that mini_scene gives."""
    m, (n, e) = mujoco.MjModel.from_xml_path(str(mini.SCENE)), mobius_sim.mini_scene()
    assert np.allclose(m.geom_surfacevel, n.geom_surfacevel, atol=1e-6)
    assert np.allclose(m.key("start").qpos, e.qpos, atol=1e-6) and np.allclose(m.key("start").ctrl, e.ctrl)
    assert ride(m, mujoco.MjData(m), "peg_2/hexagon-peg", 60) >= 1


def test_the_cameras_draw():
    m, d = mobius_sim.mini_scene()
    with mujoco.Renderer(m, 120, 160) as r:
        for camera in mini.CAMERAS:
            r.update_scene(d, camera)
            assert r.render().std() > 20, camera


def test_the_pegs_are_the_catalog_s():
    assets = AssetManager(CATALOG_DIR)
    for name in mini.PEGS:
        theirs = assets.get_path(name, "mujoco")
        for ours in (mini.HERE / "pegs" / name).iterdir():
            assert ours.read_bytes() == (type(ours)(theirs).parent / ours.name).read_bytes()
