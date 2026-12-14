"""The same settings and seed have to give the same maze, and a maze needs the numbers that were asked for."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import maze  # noqa: E402


@pytest.mark.parametrize("level", maze.LEVELS)
def test_a_seed_repeats(level):
    assert maze.make(level, 5) == maze.make(level, 5)
    if level != "slot":
        assert maze.make(level, 5)["links"] != maze.make(level, 6)["links"]


def test_a_maze_has_the_numbers_asked_for():
    n = maze.make(None, 1, turns=5, lifts=2, dead_ends=6, cols=14, rows=6)["numbers"]
    assert (n["turns"], n["lifts"], n["dead_ends"]) == (5, 2, 6)
