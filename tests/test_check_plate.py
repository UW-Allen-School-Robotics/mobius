"""The fit check has to pass our plates and catch plates that are broken on purpose.

    uv run --python 3.12 --with cadquery --with pytest python -m pytest tests
"""
import sys
import tomllib
from pathlib import Path

import cadquery as cq
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_plate as c  # noqa: E402

V, PLATES, FILES = cq.Vector, ROOT / "catalog" / "plates", ROOT / "site" / "files"


def failed(shape, kind, tmp_path):
    f = tmp_path / "plate.step"
    cq.exporters.export(cq.Workplane(obj=shape), str(f))
    return [r["rule"] for r in c.check(f, kind)[0] if not r["ok"]]


@pytest.mark.parametrize("plate", sorted(p.parent.name for p in PLATES.glob("*/plate.step")))
def test_our_plates_fit(plate):
    entry = tomllib.loads((PLATES / plate / "entry.toml").read_text())
    assert all(r["ok"] for r in c.check(PLATES / plate / "plate.step", entry.get("kind", "quadrant"), entry.get("way_in"), entry.get("passive"), entry.get("replaces"), c.through(entry))[0])


@pytest.mark.parametrize("kind", ["quadrant", "deck"])
def test_a_blank_only_lacks_a_hole(kind):
    assert [r["rule"] for r in c.check(FILES / f"blank-{kind}.step", kind)[0] if not r["ok"]] == ["A part can drop into the chute"]


def test_a_passive_plate_is_closed():
    say = "It holds the tools."
    assert all(r["ok"] for r in c.check(FILES / "blank-quadrant.step", "quadrant", passive=say)[0])
    assert [r["rule"] for r in c.check(PLATES / "shapes-quadrant" / "plate.step", "quadrant", passive=say)[0] if not r["ok"]] == ["It is closed over the chute"]


def test_a_plate_whose_tasks_need_no_drop_may_be_closed():
    assert all(r["ok"] for r in c.check(FILES / "blank-quadrant.step", "quadrant", through=False)[0])
    assert c.through({"tasks": ["set-a-dial"]}) is False
    assert c.through({"tasks": ["set-a-dial", "drop-through"]}) is True


def test_a_plate_may_be_tall(tmp_path):
    plate = c.one(c.solids(PLATES / "shapes-quadrant" / "plate.step"))
    assert failed(plate.fuse(c.box(-185, -178, 20, 28, 9, 400)), "quadrant", tmp_path) == []
    assert failed(plate.fuse(c.box(-215, -178, 20, 28, 300, 310), c.box(-185, -178, 20, 28, 9, 310)), "quadrant", tmp_path) == ["It stays inside its space"]        # it may not stick out past the edge


def test_a_deck_can_replace_the_raised_middle(tmp_path):
    hub, hole = "It fits the hub without the raised middle", cq.Solid.makeCylinder(16, 80, V(0, 154, -10))
    rod = lambda x, y, z, d, h: cq.Solid.makeCylinder(d / 2, h, V(x, y, z))
    full = c.tube(22, 195, 4, 30).fuse(c.tube(126.5, 195, 0, 5)).cut(hole, *[rod(x, y, 3, 6.6, 5) for x in (-100, 100) for y in (-40, 40)], *[rod(x, y, 3, 6.6, 5) for x in (-40, 40) for y in (-100, 100)], *[rod(x, y, 3, 5.6, 7) for x, y in ((45, 0), (-45, 0), (0, 45), (0, -45))])
    for shape, fits in ((full, True), (full.fuse(rod(45, 0, 4, 8, 7)), False), (full.fuse(rod(100, 40, 4, 8, 4)), False), (full.fuse(rod(0, 10, 4, 10, 9)), False), (full.fuse(rod(70, 0, 0, 20, 5)), False)):
        f = tmp_path / "plate.step"
        cq.exporters.export(cq.Workplane(obj=shape), str(f))
        rows = c.check(f, "deck", replaces="raised middle")[0]
        assert next(r["ok"] for r in rows if r["rule"] == hub) is fits, rows
        assert not fits or all(r["ok"] for r in rows), rows
    assert not all(r["ok"] for r in c.check(f, "deck")[0])


def test_a_deck_with_one_hole_fits(tmp_path):
    deck = c.one(c.solids(FILES / "blank-deck.step")).cut(cq.Solid.makeCylinder(16, 40, V(0, 154, -10)))
    assert failed(deck, "deck", tmp_path) == []


def test_a_roof_needs_a_way_in_and_headroom(tmp_path):
    rule, plate = "A part can drop into the chute", c.one(c.solids(PLATES / "shapes-quadrant" / "plate.step"))
    for z, named, fits in ((80, False, False), (80, True, True), (40, True, False)):      # no way in named, a good roof, and a roof too low for the longest part
        f = tmp_path / "plate.step"
        cq.exporters.export(cq.Workplane(obj=plate.fuse(c.box(-176, -130, -72, 72, z, z + 4))), str(f))
        rows = c.check(f, "quadrant", "It comes in from the side." if named else None)[0]
        assert next(r["ok"] for r in rows if r["rule"] == rule) is fits


BAD = {
    "leans over the thumbscrew": (lambda q: q.fuse(c.box(-125, -85, -10, -2, 9, 39)), "It stays inside its space"),
    "hangs into the chute's cover": (lambda q: q.fuse(c.box(-175, -155, 40, 60, -12, 1)), "It stays inside its space"),
    "crosses the seam": (lambda q: q.fuse(c.box(-130, -110, 120, 140, 0, 10)), "It stays inside its space"),
    "a pin hole is filled": (lambda q: q.fuse(c.box(-104, -96, 36, 44, 3, 9)), "The fixings match the blank"),
    "the ring is cut": (lambda q: q.cut(c.box(-196, -186, -20, 20, -1, 4)), "The outer ring is flat underneath"),
    "moved by 2 mm": (lambda q: q.translate(V(2, 0, 0)), "The fixings match the blank"),
    "on the wrong side": (lambda q: q.rotate(V(0, 0, 0), V(0, 0, 1), 180), "It faces the robot"),
}


@pytest.mark.parametrize("name", BAD)
def test_broken_plates_fail(name, tmp_path):
    change, rule = BAD[name]
    assert rule in failed(change(c.one(c.solids(PLATES / "shapes-quadrant" / "plate.step"))), "quadrant", tmp_path)


@pytest.mark.parametrize("name", sorted(p.parent.name for p in (ROOT / "catalog" / "objects").glob("*/object.step")))
def test_our_objects_fit(name):
    import check_object
    assert all(r["ok"] for r in check_object.check(ROOT / "catalog" / "objects" / name / "object.step")[0])


@pytest.mark.parametrize("size, rule", [((30, 30, 70), "It is short enough for the chute"), ((50, 50, 50), "It fits the chute's opening")])
def test_big_objects_fail(size, rule, tmp_path):
    import check_object
    f = tmp_path / "object.step"
    cq.exporters.export(cq.Workplane().box(*size), str(f))
    assert rule in [r["rule"] for r in check_object.check(f)[0] if not r["ok"]]
