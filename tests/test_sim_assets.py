"""The simulation models load through asset_manager, match their CAD, and fit each other.

    uv run --python 3.12 --group dev pytest tests/test_sim_assets.py
"""
import hashlib
import sys
from pathlib import Path

import mujoco
import numpy as np
import pytest
from asset_manager import AssetManager

from mobius_assets import CATALOG_DIR

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fit_check  # noqa: E402

ASSETS = AssetManager(CATALOG_DIR)
NAMES = ASSETS.list()
PEGS = ASSETS.by_category("peg")


def model(name):
    return mujoco.MjModel.from_xml_path(ASSETS.get_path(name, "mujoco"))


def cloud(m, group):
    """Every corner of the model's geoms in one group, in the body's frame."""
    out = []
    for g in np.flatnonzero(m.geom_group == group):
        kind, size = m.geom_type[g], m.geom_size[g]
        if kind == mujoco.mjtGeom.mjGEOM_MESH:
            k = m.geom_dataid[g]
            v = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]]
        else:
            x, y, z = (size[0], size[0], size[1]) if kind == mujoco.mjtGeom.mjGEOM_CYLINDER else size
            v = np.array([[a * x, b * y, c * z] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
        r = np.zeros(9)
        mujoco.mju_quat2Mat(r, m.geom_quat[g])
        out.append(v @ r.reshape(3, 3).T + m.geom_pos[g])
    return np.vstack(out)


def test_the_catalog_has_these_models():
    assert NAMES == ["fmb-quadrant", "hexagon-peg", "rectangle-peg", "round-peg", "shapes-quadrant"]
    assert ASSETS.resolve_alias("FMB hexagon") == "hexagon-peg"


@pytest.mark.parametrize("name", NAMES)
def test_a_model_matches_its_cad(name):
    meta, folder = ASSETS.get(name), Path(ASSETS.get_path(name, "mujoco")).parent
    assert folder.name == name
    step = folder / ("plate.step" if "plate" in meta["category"] else "object.step")
    assert meta["provenance"]["step_sha256"] == hashlib.sha256(step.read_bytes()).hexdigest(), "run tools/build_sim.py again"
    m = model(name)
    assert m.body_mass[1:].sum() == pytest.approx(meta["mass"], rel=1e-3)
    assert m.njnt == (0 if "fixture" in meta["category"] else 1)
    seen, solid = cloud(m, 2), cloud(m, 3)
    near = 2.5e-4 if "plate" in meta["category"] else 1e-4       # the print STL draws the plate's 195 mm arc with flat sides up to 0.24 mm inside it
    for side in (np.min, np.max):                                # the picture and the collision shapes share a frame
        assert side(seen, axis=0) == pytest.approx(side(solid, axis=0), abs=near)
    assert np.ptp(solid, axis=0) == pytest.approx(meta["dimensions"], abs=1e-4)


@pytest.mark.parametrize("plate", ASSETS.by_category("plate"))
@pytest.mark.parametrize("side", [1, -1])
def test_a_plates_picture_is_the_right_way_up(plate, side):
    """Rays from above and below meet the picture and the collision shapes at the same height, all over the plate."""
    m = model(plate)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)

    def height(x, y, group):
        show = np.zeros(6, np.uint8)
        show[group] = 1
        far = mujoco.mj_ray(m, d, [x, y, side], [0, 0, -side], show, 1, -1, np.zeros(1, np.int32))
        return np.nan if far < 0 else side * (1 - far)
    xy = [(x, y) for x in np.arange(-0.193, -0.13, 0.0031) for y in np.arange(-0.13, 0.13, 0.0037)]
    seen, solid = (np.array([height(x, y, g) for x, y in xy]) for g in (2, 3))
    same = np.isclose(seen, solid, atol=1e-4, equal_nan=True)
    assert np.isfinite(solid).sum() > 500 and same.mean() > 0.99       # a ray along an edge may fall either way


# The hexagon is 33.9 mm across its corners and the round hole is 35.4 mm wide, so the hexagon falls through that hole too.
PASSES = {("round-peg", "round"), ("hexagon-peg", "hexagon"), ("rectangle-peg", "rectangle"), ("hexagon-peg", "round")}


@pytest.mark.parametrize("plate", ASSETS.by_category("plate"))
@pytest.mark.parametrize("peg", PEGS)
@pytest.mark.parametrize("guided", [False, True])
def test_which_holes_a_peg_falls_through(plate, peg, guided):
    m = fit_check.world(ASSETS, plate, peg, guided, 0.002)
    d = mujoco.MjData(m)
    for h in ASSETS.get(plate)["mobius"]["holes"]:
        assert h["clearance"] == 0.0015
        at = fit_check.start(ASSETS, peg, h)
        fell = any(fit_check.drop(ASSETS, m, d, peg, h, guided, at, yaw) for yaw in np.radians(range(0, 180, 15)))
        assert fell == ((peg, h["name"]) in PASSES), h["name"]
