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
MAZES = ASSETS.by_category("maze part")
PEG_PLATES = [p for p in ASSETS.by_category("plate") if "maze" not in ASSETS.get(p)["category"]]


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
    assert NAMES == ["fmb-quadrant", "hexagon-peg", "maze-forks-3", "maze-quadrant", "maze-stairs-2", "rectangle-peg", "round-peg", "shapes-quadrant"]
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


@pytest.mark.parametrize("plate", PEG_PLATES)
@pytest.mark.parametrize("peg", PEGS)
@pytest.mark.parametrize("guided", [False, True])
def test_which_holes_a_peg_falls_through(plate, peg, guided):
    m = fit_check.world(ASSETS, plate, peg, guided, 0.002)
    d = mujoco.MjData(m)
    for h in ASSETS.get(plate)["mobius"]["holes"]:
        own = ASSETS.get(h["accepts"])["geometric_properties"]
        width = own["across_flats"] if own["type"] == "prism" else 2 * own["radius"] if own["type"] == "cylinder" else min(own["size"][:2])
        assert h["clearance"] > 0 and abs(min(h["opening"]) - width - 2 * h["clearance"]) < 1e-4       # meta.yaml rounds sizes to 0.1 mm
        at = fit_check.start(ASSETS, peg, h)
        fell = any(fit_check.drop(ASSETS, m, d, peg, h, guided, at, yaw) for yaw in np.radians(range(0, 180, 15)))
        assert fell == ((peg, h["name"]) in PASSES), h["name"]


@pytest.mark.parametrize("name", MAZES)
def test_a_maze_parts_grooves_match_its_picture(name):
    """Rays toward the axis, from all round the part, stop at the same depth on the picture and on the collision shapes."""
    m = model(name)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    middle, off = d.xpos[1], []
    for z in np.arange(-0.0290, 0.0110, 0.0021):
        for a in np.radians(np.arange(1, 360, 6)):
            out = np.array([np.cos(a), np.sin(a), 0])
            far = []
            for group in (2, 3):
                show = np.zeros(6, np.uint8)
                show[group] = 1
                far.append(mujoco.mj_ray(m, d, middle + [0, 0, z] + 0.05 * out, -out, show, 1, -1, np.zeros(1, np.int32)))
            off.append(abs(far[0] - far[1]))
    assert np.mean(np.array(off) < 2e-4) > 0.97                  # a ray along the side of a groove may fall either way


def in_the_maze(name):
    """A maze part over the plate, and a function that says whether anything touches it when the pin is at a height and an angle on the part."""
    plate, maze = ASSETS.get("maze-quadrant")["mobius"]["holes"][0], ASSETS.get(name)["mobius"]["maze"]
    s = mujoco.MjSpec()
    s.worldbody.add_frame().attach_body(mujoco.MjSpec.from_file(ASSETS.get_path("maze-quadrant", "mujoco")).body("maze-quadrant"), "plate/", "")
    s.worldbody.add_frame().attach_body(mujoco.MjSpec.from_file(ASSETS.get_path(name, "mujoco")).body(name), "part/", "")
    m = s.compile()
    d = mujoco.MjData(m)

    def touches(z, deg):
        yaw = np.radians(plate["pin"]["toward_deg"] - deg)
        d.qpos[:] = [*plate["top"][:2], plate["pin"]["height"] - z + ASSETS.get(name)["geometric_properties"]["height"] / 2, np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)]
        mujoco.mj_forward(m, d)
        return any(c.dist < -1e-4 for c in d.contact[:d.ncon])
    return maze, touches


@pytest.mark.parametrize("name", MAZES)
def test_the_pin_fits_all_the_way_through_a_maze_and_the_walls_stop_it(name):
    maze, touches = in_the_maze(name)
    way = [(-0.004, maze["way_in_deg"]), *map(tuple, maze["route"]), (0.0446, maze["route"][-1][1])]
    for (z0, a0), (z1, a1) in zip(way, way[1:]):
        turn = (a1 - a0 + 180) % 360 - 180
        assert not any(touches(z0 + (z1 - z0) * s, a0 + turn * s) for s in np.linspace(0, 1, 9))
    z, a = way[0]
    assert all(touches(0.001, a + off) for off in range(30, 360, 30))       # only one way in
    assert any(touches(z, a) for z in np.arange(0, 0.042, 0.002))           # and no straight way through
