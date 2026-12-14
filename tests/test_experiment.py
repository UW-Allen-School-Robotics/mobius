"""The experiment format: what makes two tests the same, what the checker refuses, and how a log becomes a score. Every run here is invented."""
import copy
import json
import shutil
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import experiment as x  # noqa: E402
import score  # noqa: E402

PEG = tomllib.loads((ROOT / "catalog" / "tests" / "peg.toml").read_text())
OURS = ROOT / "experiments" / "two-yam-arms" / "experiment.toml"


def pin(**change):
    bad, t = [], copy.deepcopy(PEG) | change
    return x.pin_test(t, "test", bad), bad


def test_the_name_does_not_change_the_code():
    assert x.code(pin()[0]) == x.code(pin(name="Another name", summary="Other words")[0])


@pytest.mark.parametrize("change", [dict(trials=200), dict(time_limit_s=30), dict(turning="in order"), dict(belt=dict(pick_mm_s=25, rest_mm_s=50)), dict(may_use=["task", "camera"]), dict(may_use=["task", "belts"]), dict(may_use=["task", "ask"], facts={"round-peg-1": {"goes_to": "lid-quadrant"}}, inserts=[{"id": "reader-insert", "slot": "left"}], tabletop=True), dict(tabletop=True, inserts=[{"id": "kit-tray", "slot": "left"}]), dict(tools=[{"id": "driver", "place": "driver-quadrant"}]), dict(tabletop=True),
                                    dict(objects={"round-peg": 3, "hexagon-peg": 2, "rectangle-peg": 2}), dict(quadrants=["fmb-quadrant", "shapes-quadrant", "blank", "blank"])])
def test_every_condition_changes_the_code(change):
    test, bad = pin(**change)
    assert not bad and x.code(test) != x.code(pin()[0])


@pytest.mark.parametrize("change, says", [(dict(quadrants=["fmb-quadrant"]), "four quadrants"), (dict(quadrants=["nothing", "blank", "blank", "blank"]), "no plate"), (dict(objects={"headless-screw": 2}), "suits"), (dict(objects={"round-peg": 0}), "how many"),
                                         (dict(turning="robot"), "table"), (dict(inserts=[{"id": "kit-tray"}]), "tabletop"), (dict(tabletop=True, inserts=[{"id": "nothing"}]), "no insert"), (dict(may_use=["task", "ask"], facts={"round-peg-1": {"goes_to": "bin"}}), "reader-insert"), (dict(quadrants=["drawer-quadrant", "blank", "blank", "blank"], objects={"round-peg": 1}), "needs a task"), (dict(speed=3), "not a setting"), (dict(may_use=["task", "ask"]), "go together"), (dict(may_use=["task", "ask"], facts={"ball-1": {"goes_to": "bin"}}), "an object's name")])
def test_the_checker_refuses(change, says):
    test, bad = pin(**change)
    assert test is None and any(says in b for b in bad), bad


def test_a_passive_plate_has_no_trials():
    test, bad = pin(quadrants=["fmb-quadrant", "kit-quadrant", "blank", "blank"])
    assert not bad and "task" not in test["quadrants"][1] and x.code(test) != x.code(pin()[0])
    assert any("a plate with a task" in b for b in pin(quadrants=["kit-quadrant", "blank", "blank", "blank"])[1])
    assert any("stays in front" in b for b in pin(quadrants=["kit-quadrant", "fmb-quadrant", "blank", "blank"], turning="same")[1])
    assert any("only holds things" in b for b in pin(quadrants=["fmb-quadrant", {"plate": "kit-quadrant", "task": "fmb-insertion"}, "blank", "blank"])[1])


@pytest.mark.parametrize("extra, fine", [('[notify]\nwebhook = "https://chat.example.org/a"\non = ["fault", "parts"]', True), ('[census]\nwhen_missing = "go_on"', True), ('[notify]\nwebhook = "http://chat.example.org/a"\non = ["fault"]', False),
                                          ('[notify]\nwebhook = "https://chat.example.org/a"\non = ["jam"]', False), ('[census]\nwhen_missing = "maybe"', False), ('[census]\nwhen_missing = "ask"\nif_no_answer = "end"\nafter_min = 45', True), ('[census]\nafter_min = 0', False), ('[census]\nwhen_missing = "wait"\nafter_min = 10', False)])
def test_messages_and_missing_parts(extra, fine, tmp_path):
    (tmp_path / "experiment.toml").write_text(OURS.read_text() + "\n" + extra + "\n")
    bad, _, pinned = x.check(tmp_path)
    assert (not bad) is fine
    assert not fine or pinned["test_code"] == x.code(pin()[0])


def test_the_reader_can_sit_on_the_turntable():
    ask = dict(may_use=["task", "ask"], facts={"round-peg-07": {"goes_to": "fmb-quadrant"}})
    assert pin(quadrants=["fmb-quadrant", "reader-quadrant", "blank", "blank"], **ask)[0]
    assert pin(**ask)[0] is None


def test_a_deck_covers_the_whole_turntable():
    pegs = dict(objects={"grooved-round-peg": 2}, turning="robot", may_use=["task", "table"])
    test, bad = pin(quadrants=["trapped-maze-deck"], **pegs)
    assert not bad and test["quadrants"][0]["task"] == "trapped-maze"
    assert "trapped" in x.plan(tomllib.loads(OURS.read_text()), test)
    assert any("only plate" in b for b in pin(quadrants=["trapped-maze-deck", "blank", "blank", "blank"], **pegs)[1])


def test_our_own_setup_is_valid():
    bad, missing, pinned = x.check(OURS.parent)
    assert not bad and pinned["test_code"] == x.code(pin()[0])
    assert sum("a design value" in m for m in missing) == 3                # both arms and the top camera, until someone measures them


def test_an_estimated_place_is_listed(tmp_path):
    (tmp_path / "experiment.toml").write_text(OURS.read_text().replace('known = "design"', 'known = "estimated"', 1))
    bad, missing, _ = x.check(tmp_path)
    assert not bad and sum("an estimate" in m for m in missing) == 1


@pytest.mark.parametrize("old, new, says", [('on = "left"', 'on = "middle"', "on one of the arms"), ("x = -490, y = 150", "x = -100, y = 150", "inside the belts"), ('known = "design"', 'known = "maybe"', "known is one of"), ('id = "right"', 'id = "left"', "used twice")])
def test_a_wrong_robot_is_refused(old, new, says, tmp_path):
    text = OURS.read_text()
    assert old in text
    (tmp_path / "experiment.toml").write_text(text.replace(old, new, 1))
    assert any(says in b for b in x.check(tmp_path)[0])


def ended(outcome, t=20.0, **more):
    return dict(kind="trial_ended", data=dict(outcome=outcome, duration_s=t, **more))


def test_the_score():
    s = score.score([ended("success", 10)] * 6 + [ended("wrong_hole")] * 2 + [ended("unconfirmed"), ended("stuck"), ended("void"), dict(kind="gate", data={})])
    assert (s["trials"], s["successes"], s["void"], s["unconfirmed"]) == (10, 6, 1, 1)
    assert s["finished"] == 0.6 and s["range95"][0] < 0.6 < s["range95"][1] and s["median_time_s"] == 10
    assert s["progress"] is None                                      # no trial says how many steps it finished
    with pytest.raises(ValueError):
        score.score([ended("won")])


def test_progress_counts_the_steps_of_a_failed_trial():
    assert score.score([ended("success"), ended("timeout", steps_done=1, steps=2)])["progress"] == 0.75


def test_a_run_needs_its_lock_and_all_its_trials(tmp_path):
    shutil.copy(OURS, tmp_path / "experiment.toml")
    _, _, pinned = x.check(tmp_path)
    (tmp_path / "experiment.lock").write_text(json.dumps(pinned))
    log = lambda n: (tmp_path / "log.jsonl").write_text("\n".join(json.dumps(ended("success")) for _ in range(n)))
    log(400)
    bad, row = score.entry(tmp_path)
    assert not bad and row["test"] == pinned["test_code"] and row["trials"] == 400
    log(399)
    assert "399 trials" in score.entry(tmp_path)[0][0]
    log(400)
    (tmp_path / "experiment.lock").write_text(json.dumps(pinned | dict(test_code="MB-00000")))
    assert any("by hand" in b for b in score.entry(tmp_path)[0])
    (tmp_path / "experiment.lock").write_text(json.dumps(pinned))
    (tmp_path / "experiment.toml").write_text(OURS.read_text() + "\n")
    assert any("changed after" in b for b in score.entry(tmp_path)[0])


def test_close_robots_share_a_place():
    rows = [dict(id=i, test="MB-1", runs_on=on, **score.score([ended("success")] * k + [ended("stuck")] * (400 - k))) for i, k, on in (("a", 240, "real"), ("b", 250, "real"), ("c", 120, "real"), ("d", 10, "sim"))]
    assert [(r["id"], r["place"]) for r in score.places(rows)] == [("b", 1), ("a", 1), ("d", 1), ("c", 3)]
