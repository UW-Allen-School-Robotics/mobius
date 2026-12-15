"""The report cards have to refuse a claim with no proof, and work out their own levels.

    uv run --python 3.12 --with pytest python -m pytest tests/test_published.py
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import published as p  # noqa: E402

HEAD = 'name = "A"\nkind = "B"\nby = "C"\nlink = "https://example.org"\nunit = ["task", "tasks"]\norder = 1\ngraded = "2026-12-15"\nhow = "names"\ncounted = "D"\nbasis = "E"\nsays = "S"\n'
GROUP = '[[group]]\nitems = ["One", "Two"]\nneeds = ["wide-chutes"]\nreset = ["recycled", "self"]\nwhy = "W"\n'
MARK = '[[mark]]\nitem = "One"\nlevel = "simulated"\nenvironment = "E"\npolicy = "P"\ntrials = 20\nsuccesses = 16\ndate = "2026-12-15"\n'


def read(tmp_path, text):
    (tmp_path / "a").mkdir(exist_ok=True)
    (tmp_path / "a" / "card.toml").write_text(HEAD + text)
    return p.card(tmp_path / "a", p.changes(ROOT / "catalog" / "changes.toml", []), tmp_path / "results")


def test_our_cards_pass():
    bad = []
    d = p.cards(ROOT / "catalog", ROOT / "results", bad)
    assert not bad
    for c in d["cards"]:
        assert sum(x["likely"] for x in c["counts"].values()) == c["total"] == sum(c["resets"].values()) + c["counts"]["open"]["likely"]


def test_the_hardest_change_sets_the_level(tmp_path):
    c, bad = read(tmp_path, GROUP + '[[group]]\nitems = ["Three"]\nneeds = ["wide-chutes", "stand-in", "flat-top"]\nreset = ["confederate"]\nwhy = "W"\n' + MARK)
    assert not bad
    assert {k: v["likely"] for k, v in c["counts"].items() if v["likely"]} == {"small": 2, "stand-in": 1}
    assert c["needs"]["wide-chutes"] == 3 and c["resets"] == dict(digital=0, driven=0, recycled=0, self=2, confederate=1)
    assert c["counts"]["small"]["simulated"] == 1


def test_the_letter_follows_from_the_facts(tmp_path):
    group = lambda name, reset, more="": f'[[group]]\nitems = ["{name}"]\nneeds = ["flat-top"]\nreset = ["{reset}"]\nwhy = "W"\n{more}'
    c, bad = read(tmp_path, group("1", "digital") + group("2", "self", "fixture = true\n") + group("3", "self", 'better = { change = "belts", grade = "A" }\n')
                  + group("4", "confederate", 'start = "S"\n') + group("5", "digital", 'unsuited = "S"\n'))
    assert not bad
    assert {g["items"][0]: g["grade"] for g in c["group"]} == {"1": "A", "2": "B", "3": "C", "4": "D", "5": "F"}         # the flat top lowers none of them
    assert c["grade"] == "C" and c["after"] == "B" and c["ups"] == [dict(change="belts", start="C", end="A", count=1)]


def test_a_card_earns_an_a_plus_with_tasks_of_our_own(tmp_path):
    a = '[[group]]\nitems = ["One"]\nneeds = []\nreset = ["digital"]\nwhy = "W"\n'
    for name in ("gears", "maze"):
        (tmp_path.parent / "tasks" / name).mkdir(parents=True, exist_ok=True)
        (tmp_path.parent / "tasks" / name / "entry.toml").touch()
    c, bad = read(tmp_path, 'more = ["gears", "maze"]\nadds = "S"\n' + a)
    assert not bad and c["grade"] == "A+"
    assert read(tmp_path, 'more = ["gears", "maze"]\nadds = "S"\n' + a.replace("digital", "self"))[0]["grade"] == "C"         # the card has to earn its A first
    for wrong in ('more = ["gears"]\nadds = "S"\n', 'more = ["gears", "a-task-we-lack"]\nadds = "S"\n', 'more = ["gears", "maze"]\n'):
        assert "more names two or more tasks" in read(tmp_path, wrong + a)[1][0]


@pytest.mark.parametrize("text, says", [
    (GROUP + 'better = { change = "belts", grade = "C" }\n', "a grade above C"),
    (GROUP + 'better = { change = "magic", grade = "A" }\n', "a change from changes.toml"),
    (GROUP.replace("wide-chutes", "magic"), "has no 'magic'"),
    (GROUP.replace('"Two"', '"One"'), "there twice"),
    (GROUP.replace('["recycled", "self"]', "[]"), "needs a reset"),
    (GROUP + MARK.replace('"One"', '"Nine"'), "no group has it"),
    (GROUP + MARK.replace("trials = 20\n", ""), "a simulated mark needs"),
    (GROUP + MARK.replace("successes = 16", "successes = 0"), "at least one success"),
    (GROUP + '[[mark]]\nitem = "One"\nlevel = "tested"\nrun = "nowhere"\n', "a folder in results"),
])
def test_a_bad_card_is_refused(tmp_path, text, says):
    c, bad = read(tmp_path, text)
    assert c is None and any(says in b for b in bad), bad
