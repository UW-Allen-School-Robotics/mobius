"""The insert check passes every insert in the catalog and names what is wrong with a bad one."""
import sys
from pathlib import Path

import cadquery as cq
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_insert import check  # noqa: E402

BLANK = ROOT / "site" / "files" / "blank-insert.step"


def failed(shape, tmp_path, **kw):
    cq.exporters.export(shape, str(tmp_path / "x.step"))
    return [r["rule"] for r in check(tmp_path / "x.step", **kw)[0] if not r["ok"]]


def test_the_blank_passes():
    assert all(r["ok"] for r in check(BLANK)[0])


@pytest.mark.parametrize("change, rule", [
    (lambda b: b.union(cq.Workplane().box(110, 20, 10).translate((0, 0, 11))), "It stays inside its space"),
    (lambda b: b.union(cq.Workplane().box(20, 20, 110, centered=(True, True, False)).translate((0, 0, 6))), "It stays inside its space"),
    (lambda b: b.cut(cq.Workplane().box(10, 30, 20).translate((57, 0, 0))), "The rim rests on the ledge"),
    (lambda b: b.union(cq.Workplane().box(24, 24, 6, centered=(True, True, False)).translate((-47.5, 0, 0))), "A hand can lift it out"),
])
def test_a_bad_insert_is_named(change, rule, tmp_path):
    assert rule in failed(change(cq.importers.importStep(str(BLANK))), tmp_path)


def test_an_insert_can_say_how_to_lift_it(tmp_path):
    full = cq.importers.importStep(str(BLANK)).union(cq.Workplane().box(24, 24, 6, centered=(True, True, False)).translate((-47.5, 0, 0)))
    assert not failed(full, tmp_path, lifts_by="Pinch a wall.")
