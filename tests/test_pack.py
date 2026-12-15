"""The turntable's packing check, and the report cards that rest on it.

    uv run --python 3.12 --group dev pytest tests/test_pack.py
"""
import math
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pack  # noqa: E402

PUBLISHED = ROOT / "catalog" / "published"
bolted, loose = lambda w, d, opens=0: ("fixture", w, d, True, opens), lambda w, d: ("part", w, d, False, 0)


def test_a_layout_keeps_every_rule():
    layout = pack.pack([bolted(255, 221, 160), loose(107, 107)])
    boxes = {n: pack.corners(*(np.array([float(v)]) for v in (x, y, math.radians(t))), *((255, 221) if n == "fixture" else (107, 107)))[0] for n, x, y, t in layout}
    assert all(np.linalg.norm(b, axis=1).max() <= 310.01 and b[:, 1].max() <= 0 for b in boxes.values())
    assert pack.apart(boxes["part"][None], boxes["fixture"], 24)[0]


@pytest.mark.parametrize("things, fits", [
    ([bolted(400, 210)], True),
    ([bolted(620, 285)], False),                       # as wide and as deep as it can be, but not both at once
    ([bolted(464, 464)], False),                       # a chess board
    ([loose(107, 107), loose(138, 137)], True),        # a bowl and a plate
    ([loose(230, 230), loose(230, 230)], False),
    ([bolted(345, 263)], False),                       # its corners reach 326 mm
])
def test_known_cases(things, fits):
    assert (pack.pack(things) is not None) == fits


def test_an_open_drawer_keeps_its_space():
    """Beside the cabinet there is room for a plate on each side, until its drawers need one of them."""
    assert pack.pack([bolted(200, 200), loose(140, 140), loose(140, 140)])
    assert not pack.pack([bolted(200, 290, 300), loose(140, 140), loose(140, 140)])


@pytest.mark.parametrize("folder", sorted(p.parent.name for p in PUBLISHED.glob("*/sizes.toml")))
def test_the_card_agrees_with_the_check(folder):
    card, found = tomllib.loads((PUBLISHED / folder / "card.toml").read_text()), pack.fits(PUBLISHED / folder / "sizes.toml")
    needs = {item: g.get("needs", ["open"]) for g in card["group"] for item in g["items"]}
    if "*" in found:                                   # one answer for everything on the card
        found = {item: found["*"] for item in needs}
    assert set(found) <= set(needs)
    wrong = [item for item, layout in found.items() if (layout is not None) != ("flat-top" not in needs[item])]
    assert not wrong
