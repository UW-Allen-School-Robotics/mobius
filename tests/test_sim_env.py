"""The episode environment starts the same way for the same seed, and scores every outcome as docs/api.md says.

    uv run --python 3.12 --group dev pytest tests/test_sim_env.py
"""
import importlib.util
import json
from pathlib import Path

import gymnasium as gym
import mujoco
import numpy as np
import pytest

import mobius_sim
from mobius_sim import AbcObservation, BottlesScene, InsertionEnv, SimCell, TwoArmEnv, yam, yam_cell
from mobius_sim.scripted import ScriptedInsert, ScriptedRecovery, script
from mobius_sim.yam_cell import FIXED_BIN


def make(**k):
    return InsertionEnv(yam(), cameras=False, **k)


def put(env, xyz, quat=(1, 0, 0, 0)):
    """Moves the peg by hand."""
    env.d.qpos[env.padr:env.padr + 7] = [*xyz, *quat]
    env.d.qvel[:] = 0


def wait(env, seconds=2.0):
    hold = np.r_[env.robot.home, 0]
    for _ in range(int(seconds * 30)):
        _, reward, over, late, info = env.step(hold)
        if over or late:
            return reward, over, late, info
    return None


def hole(env, gate):
    return np.array(env.judge.gates[gate]["top"]) + [0, 0, 0.284]


def test_the_tool_closes_along_x_and_points_along_z():
    env = make()
    env.reset(seed=0)
    r = env.d.site("robot/fingertips").xmat.reshape(3, 3)
    apart = r.T @ (env.d.geom("robot/left_pad").xpos - env.d.geom("robot/right_pad").xpos)
    assert abs(apart[0]) > 0.09 and np.abs(apart[1:]).max() < 1e-3
    assert (r.T @ (env.d.site("robot/fingertips").xpos - env.d.geom("robot/left_pad").xpos))[2] > 0


def test_the_holes_have_the_apis_names():
    env = make(object="hexagon-peg")
    _, info = env.reset(seed=0)
    assert info["trial"] == dict(task="fmb-insertion", quadrant="fmb-quadrant", object="hexagon-peg", hole="middle", time_limit_s=60.0, instruction="Put the hexagon peg through its hole.")
    assert [env.judge.gates[g]["name"] for g in ("hole_left", "hole_middle", "hole_right")] == ["round", "hexagon", "rectangle"]


def test_the_same_seed_starts_the_same_trial():
    a, b = make(), make()
    for seed in range(4):
        a.reset(seed=seed), b.reset(seed=seed)
        assert a.object == b.object and np.array_equal(a.d.qpos, b.d.qpos)
    assert len({make().reset(seed=s)[1]["trial"]["object"] for s in range(12)}) == 3


def test_the_peg_stands_still_on_the_belt():
    env = make()
    for seed in range(5):
        env.reset(seed=seed)
        before = env.d.xpos[env.part].copy()
        assert wait(env, 1.0) is None
        assert np.linalg.norm(env.d.xpos[env.part] - before) < 1e-3


def test_a_peg_through_its_own_hole_is_a_success():
    env = make(object="hexagon-peg")
    env.reset(seed=0)
    put(env, hole(env, "hole_middle") + [0, 0, 0.032])
    reward, over, late, info = wait(env)
    assert (reward, over, late, info["outcome"], info["is_success"]) == (1.0, True, False, "success", True)
    assert [e["kind"] for e in env.judge.events] == ["trial_started", "gate", "tag", "trial_ended"]
    with pytest.raises(RuntimeError):
        env.step(env.action_space.low)


def test_the_hexagon_through_the_round_hole_is_the_wrong_hole():
    env = make(object="hexagon-peg")
    env.reset(seed=0)
    put(env, hole(env, "hole_left") + [0, 0, 0.032])
    reward, over, _, info = wait(env)
    assert (reward, over, info["outcome"], info["is_success"]) == (0.0, True, "wrong_hole", False)


def test_a_peg_on_the_board_is_missed():
    env = make()
    env.reset(seed=0)
    put(env, [-0.40, -0.20, 0.10])
    assert wait(env)[3]["outcome"] == "missed"


def test_time_runs_out():
    env = make(time_limit_s=0.5)
    env.reset(seed=0)
    reward, over, late, info = wait(env)
    assert (reward, over, late, info["outcome"]) == (0.0, False, True, "timeout")
    assert env.judge.events[-1]["data"]["duration_s"] == 0.5


def test_a_peg_left_in_a_hole_is_stuck():
    env = make(object="round-peg", time_limit_s=0.1)
    env.reset(seed=0)
    env.m.opt.gravity[:] = 0                         # nothing pulls it through
    put(env, hole(env, "hole_left") + [0, 0, 0.005])
    assert wait(env)[3]["outcome"] == "stuck"


@pytest.mark.parametrize("why", ["timeout", "done"])
def test_a_peg_that_is_still_falling_counts(why):
    env = make(object="round-peg", time_limit_s=1 / 30 if why == "timeout" else 60)
    env.reset(seed=0)
    put(env, hole(env, "hole_left") + [0, 0, 0.032])
    if why == "timeout":
        reward, over, late, info = wait(env)
        assert (reward, over, late, info["outcome"]) == (1.0, True, False, "success")
    else:
        assert env.close_trial("done") == "success"


def test_a_lifted_peg_counts_as_the_first_step():
    env = make(object="hexagon-peg")
    env.reset(seed=0)
    policy = ScriptedInsert(env)
    policy.reset()
    while not policy.inserting:
        env.step(policy.act())
    assert env.judge.picked and env.close_trial("gave_up") == "gave_up"
    assert env.judge.events[-1]["data"]["steps_done"] == 1


@pytest.mark.parametrize("peg", ["round-peg", "hexagon-peg", "rectangle-peg"])
def test_a_recovery_starts_off_target_and_ends_in_the_hole(peg):
    env = make(object=peg)
    env.reset(seed=5)
    policy = ScriptedRecovery(env)
    policy.reset(rng=np.random.default_rng(5))
    started = None
    while env.judge.outcome is None:
        action = policy.act()
        if policy.correcting and started is None:
            started = env.d.xpos[env.part] - env.target
            assert env.judge.picked and env.held()
        env.step(action)
    assert np.hypot(*started[:2]) > 0.003 and env.judge.outcome == "success"


@pytest.mark.parametrize("part", ["maze-stairs-2", "maze-forks-3"])
def test_the_script_steers_a_part_through_its_maze(part):
    env = make(plate="maze-quadrant")
    _, info = env.reset(seed=3, options=dict(object=part, hole="left"))
    assert info["trial"]["hole"] == "left" and info["trial"]["instruction"] == "Steer the maze part through the left hole."
    policy = script(env)
    policy.reset()
    while env.judge.outcome is None:
        env.step(policy.act())
    end = env.judge.events[-1]["data"]
    assert (end["outcome"], end["hole"], end["steps_done"], end["steps"]) == ("success", "hole_left", 3, 3)


def test_the_maze_holds_a_part_that_is_only_dropped():
    """At the way in it falls as far as the first corner, and anywhere else it stays on top of the pin."""
    env = make(plate="maze-quadrant", object="maze-stairs-2", time_limit_s=2)
    maze = env.assets.get("maze-stairs-2")["mobius"]["maze"]
    for off, entered in ((0, True), (90, False)):
        env.reset(seed=0, options=dict(hole="middle"))
        yaw = np.radians(180 - maze["way_in_deg"] - off)
        put(env, env.target + [0, 0, 0.032], (np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)))
        assert wait(env, 3)[3]["outcome"] == "stuck" and env.judge.entered == entered


def test_a_maze_trial_names_one_hole():
    env = make(plate="maze-quadrant")
    assert {env.reset(seed=s)[1]["trial"]["hole"] for s in range(12)} == {"left", "middle", "right"}
    env.reset(seed=0, options=dict(hole="left"))
    put(env, hole(env, "hole_right") + [0, 0, -0.08])
    assert wait(env)[3]["outcome"] == "wrong_hole"
    with pytest.raises(ValueError):
        env.reset(options=dict(hole="top"))


def test_the_robot_gets_only_what_the_experiment_allows():
    assert list(InsertionEnv(yam()).cameras) == ["wrist", "top"]
    assert list(InsertionEnv(yam(), may_use=("task", "camera")).cameras) == ["wrist", "top", "overhead"]


def test_the_top_camera_is_where_i2rts_station_has_it():
    """Their README: 60 degrees below level, on the arms' midline, and the axis meets the bases' plane 384 mm in front of them."""
    env = make()
    env.reset(seed=0)
    c = env.d.camera("top")
    look = -c.xmat.reshape(3, 3)[:, 2]
    meets = c.xpos + look * (env.robot.base[2] - c.xpos[2]) / look[2]
    assert c.xpos - [env.robot.base[0], 0, env.robot.base[2]] == pytest.approx([-0.166, 0, 0.954])
    assert meets[:2] - [env.robot.base[0], 0] == pytest.approx([0.384, 0], abs=2e-3)


def test_the_trial_loop_from_the_api(tmp_path):
    log = tmp_path / "log.jsonl"
    cell = SimCell(yam(), trials=3, seed=1, cameras=False, log=log)
    policy = ScriptedInsert(cell.env)
    seen = []
    while trial := cell.next_trial():
        if trial.number == 1:
            policy.reset(trial.task, trial.object)
            while trial.running:
                cell.robot.step(policy.act(cell.robot.observe()))
        elif trial.number == 2:
            trial.give_up("testing")
        else:
            trial.done()
        seen.append(trial)
    assert [t.outcome for t in seen] == ["success", "gave_up", "missed"]
    score = cell.score()
    assert (score["trials"], score["successes"], score["rate"]) == (3, 1, 0.333)
    ends = [x["data"] for x in map(json.loads, log.read_text().splitlines()) if x["kind"] == "trial_ended"]
    assert [(e["steps_done"], e["steps"]) for e in ends] == [(2, 2), (0, 2), (0, 2)]
    assert [json.loads(x)["data"]["outcome"] for x in log.read_text().splitlines() if '"trial_ended"' in x] == ["success", "gave_up", "missed"]


@pytest.mark.parametrize("name", ["mobius/fmb-insertion-v0", "mobius/drop-through-v0", "mobius/maze-v0"])
def test_gymnasium_accepts_the_environment(name):
    from gymnasium.utils.env_checker import check_env
    env = gym.make(name, robot=mobius_sim.yam(), image_size=(96, 128))
    check_env(env.unwrapped, skip_render_check=True)


@pytest.mark.parametrize("name", ["mobius/fmb-insertion-two-arms-v0", "mobius/drop-through-two-arms-v0", "mobius/maze-two-arms-v0"])
def test_gymnasium_accepts_two_arms(name):
    from gymnasium.utils.env_checker import check_env
    check_env(gym.make(name, image_size=(96, 128)).unwrapped, skip_render_check=True)


def test_two_arms_use_abcs_layout():
    """[left joints 1-6, left gripper, right joints 1-6, right gripper], each gripper 1 when open, and ABC's camera names."""
    env = TwoArmEnv(image_size=(48, 64))
    obs, _ = env.reset(seed=0)
    assert env.action_space.shape == obs["agent_pos"].shape == (14,)
    assert list(obs["pixels"]) == ["top", "left", "right"]
    assert obs["agent_pos"][[6, 13]] == pytest.approx([1, 1], abs=0.01)             # home, with both hands open
    left = env.m.jnt_qposadr[env.m.joint("left/left_finger").id]
    right = env.m.jnt_qposadr[env.m.joint("right/left_finger").id]
    home = np.r_[env.arms["left"].home, 0.0, env.arms["right"].home, 1.0]           # close the left hand only
    for _ in range(30):
        obs, *_ = env.step(home)
    assert env.d.qpos[left] < 0.005 and env.d.qpos[right] > 0.045
    assert obs["agent_pos"][6] < 0.1 and obs["agent_pos"][13] > 0.95


def test_abcs_observation():
    obs, _ = AbcObservation(TwoArmEnv(image_size=(48, 64))).reset(seed=0)
    assert obs["state"].shape == (14,) and obs["prompt"].startswith("Put the")
    assert {c: v.shape for c, v in obs["images"].items()} == {c: (3, 48, 64) for c in ("top", "left", "right")}
    assert all(obs["masks"].values())


@pytest.mark.parametrize("plate", ["fmb-quadrant", "maze-quadrant"])
def test_the_left_arm_does_the_task_beside_the_right(plate):
    """The scripted arm drives the left arm, and the right arm holds still."""
    env = TwoArmEnv(plate=plate, cameras=False)
    obs, _ = env.reset(seed=0)
    still = obs["agent_pos"][7:13].copy()
    policy = script(env)
    policy.reset()
    while env.judge.outcome is None:
        obs, *_ = env.step(env.both(policy.act()))
        assert np.abs(obs["agent_pos"][7:13] - still).max() < 0.005
    assert env.judge.outcome == "success"


def test_abcs_spacing():
    env = TwoArmEnv(spacing=mobius_sim.env.ABC_SPACING, cameras=False)
    env.reset(seed=0)
    assert [round(a.base[1], 3) for a in env.arms.values()] == [0.31, -0.31]


# --- bottles on the flat top ---------------------------------------------------------------------------------------------------------

EXPERIMENT = Path(__file__).parents[1] / "experiments" / "abc-bottles"


@pytest.fixture(scope="module")
def bottles():
    return BottlesScene(bin_at=FIXED_BIN)


@pytest.mark.parametrize("seed", [0, 4])
def test_the_scripted_arm_lays_the_bottles_out(bottles, seed):
    bottles.reset(seed)
    bin_before = bottles.d.qpos[bottles.binadr:bottles.binadr + 2].copy()
    assert bottles.setup() and len(bottles.placed) == bottles.count
    assert all(abs(bottles.d.xpos[b][2] - yam_cell.TABLE - 0.026) < 0.006 for b in bottles.bottles)                      # lying on the top, not standing or fallen in
    assert np.abs(bottles.d.qpos[bottles.binadr:bottles.binadr + 2] - bin_before).max() < 0.005                        # and the arm never knocked the bin
    assert np.abs(bottles.state() - yam_cell.INIT_Q).max() < 0.06 and bottles.in_bin() == 0


def test_the_same_seed_lays_out_the_same_bottles(bottles):
    ends = []
    for _ in range(2):
        bottles.reset(0)
        bottles.setup()
        ends.append(bottles.d.qpos.copy())
    assert np.array_equal(*ends)


def test_a_bottle_counts_once_it_drops_into_the_bin(bottles):
    bottles.reset(0)
    place = bottles.d.qpos[bottles.binadr:bottles.binadr + 3]
    bottles.d.qpos[bottles.badr[0]:bottles.badr[0] + 7] = [*(place + [0, 0, 0.25]), 2 ** -0.5, 2 ** -0.5, 0, 0]              # upright, over the bin
    for _ in range(45):
        bottles.step(yam_cell.INIT_Q)
    assert bottles.in_bin() == 1
    bottles.d.qpos[bottles.badr[0]:bottles.badr[0] + 2] += [0.2, 0.0]
    mujoco.mj_forward(bottles.m, bottles.d)
    assert bottles.in_bin() == 0


def test_the_policy_sees_what_abcs_simulator_gives(bottles):
    bottles.reset(0)
    seen = bottles.observation("sim throw plastic bottles in bin")
    assert seen["state"].shape == (14,) and {k: v.shape for k, v in seen["images"].items()} == dict.fromkeys(("top", "left", "right"), (3, 168, 224))
    assert all(v.std() > 5 for v in seen["images"].values())


def test_abcs_bin_places_stay_clear_of_the_hatch():
    scene = BottlesScene()
    for seed in range(8):
        scene.reset(seed)
        x, y = scene.d.qpos[scene.binadr:scene.binadr + 2]
        assert -0.333 < x < -0.172 and abs(y) < 0.25 and not scene._over_hatch(x, y, yam_cell.BIN["half"] * scene.bin_scale)


def test_the_published_score_matches_the_log():
    spec = importlib.util.spec_from_file_location("bottles_score", EXPERIMENT / "score.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    s = tool.score(EXPERIMENT / "trials.jsonl")
    low, high = tool.wilson(s["successes"], s["trials"])
    text = (EXPERIMENT / "README.md").read_text()
    assert f"| {s['successes']} of {s['trials']} | {low:.0%}".rstrip("%") in text and f"to {high:.0%} |" in text
    seeds = [json.loads(line)["seed"] for line in open(EXPERIMENT / "trials.jsonl")]
    assert seeds == list(range(2026, 2066))
