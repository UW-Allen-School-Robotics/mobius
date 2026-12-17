# MÖBIUS in simulation

Run a policy on a MÖBIUS task without the hardware. The simulation gives out trials, reports events and scores outcomes with the same names as the
[API](api.md), so one policy loop can run on both.

**This is a first version.** It has one arm, one part at a time and three tasks. The arm stands on a 250 mm riser, as in
[our setup](../experiments/two-yam-arms/experiment.toml).

| Environment | Plate | Task |
|---|---|---|
| `mobius/fmb-insertion-v0` | `fmb-quadrant` | Put a peg through a hole 50 mm deep |
| `mobius/drop-through-v0` | `shapes-quadrant` | Put a peg through a hole 10 or 24 mm deep |
| `mobius/maze-v0` | `maze-quadrant` | Steer a part past the pin in a hole, through the maze cut into the part |

## Install

You need Python 3.11 or later.

```sh
pip install "mobius_assets[sim] @ git+https://github.com/UW-Allen-School-Robotics/mobius"
```

This installs the pegs, the plates, the arm and all three environments.

## Run one trial

```python
import gymnasium as gym
import mobius_sim

env = gym.make("mobius/fmb-insertion-v0", robot=mobius_sim.yam(), object="hexagon-peg")
observation, info = env.reset(seed=0)
print(info["trial"]["instruction"])              # Put the hexagon peg through its hole.
observation, reward, terminated, truncated, info = env.step(env.action_space.sample())
```

| What | Value |
|---|---|
| Action | Each joint's target angle in radians, then the gripper from 0 (open) to 1 (closed), 30 times a second |
| `agent_pos` | The same numbers, measured |
| `pixels` | The robot's own two cameras, `wrist` and `top`. `may_use=("task", "camera")` adds MÖBIUS's `overhead` camera. |
| Reward | 1 when the trial ends in a success, and 0 otherwise |
| `info["outcome"]` | How the trial ended, in the API's words |
| Start | The same seed gives the same peg in the same place. Leave out `object` to get a peg at random. |
| Time limit | 60 seconds |

## Run a set of trials

```python
from mobius_sim import SimCell, yam
from mobius_sim.scripted import script               # or your own policy

cell = SimCell(yam(), trials=20, seed=7, log="events.jsonl")
policy = script(cell.env)
while trial := cell.next_trial():
    policy.reset(trial.task, trial.object)
    while trial.running:
        cell.robot.step(policy.act(cell.robot.observe()))
print(cell.score())
```

## The maze

Every hole in the maze plate has a pin and takes any maze part, so each trial names one hole. `trial.hole` is `left`, `middle` or `right`, and the
instruction says it too. Pass `options=dict(object="maze-forks-3", hole="left")` to `reset()` to choose.

A maze trial has three steps: pick the part, find the way in, and bring the part through. The simulation counts the second step when the middle of the
part's underside is below the pin.

`ScriptedMaze` knows the way through, because it reads the route from the part's `meta.yaml`. A policy that you test shouldn't. Sometimes the wrist can't
turn far enough for the whole maze. Then the script turns the part on the belt first and takes hold again.

## How a trial ends

| Outcome | What happened in the simulation |
|---|---|
| `success` | The whole peg passed the beam under its own hole |
| `wrong_hole` | It passed the beam under a hole that the trial didn't name |
| `missed` | It left the belt and passed no hole, or the robot called `done()` too early |
| `timeout` | Time ran out |
| `stuck` | Time ran out, or the robot called `done()`, with the peg left in a hole |
| `gave_up` | The robot called `give_up()` |

A trial that closes waits 2 seconds, as the API says, so a peg that is still falling counts. The simulation skips the API's 5 seconds for letting go,
because it can tell whether the robot still holds the peg. A held peg ends as `timeout`, or as `missed` after `done()`.

## What it leaves out

- **The belts stand still,** and only belt A is there. The peg starts standing on it.
- **Only the front quadrant is there.** The other three, the fence, the chute and the camera post are missing.
- **Friction, mass and the arm's gains are estimates.** Use a score here to compare policies in simulation.
- **It comes with a scripted policy.** `mobius_sim.scripted` reads the peg's true place. It shows that the task can be
  done, and its score isn't a baseline. It succeeded in 36 of 36 trials, 12 on each plate.

## Record demonstrations

`tools/record_demos.py` records the scripted policy as a [LeRobot](https://github.com/huggingface/lerobot) dataset on your computer. It keeps only
successes, and it uploads nothing. `--check` loads the dataset and replays every recorded action.

```sh
uv run --python 3.12 --group dev --with "lerobot[dataset]==0.7.1" python tools/record_demos.py demos/fmb --each 50
uv run --python 3.12 --group dev --with "lerobot[dataset]==0.7.1" python tools/record_demos.py demos/fmb --check
```

- **Add recoveries.** `--recoveries` starts with the held peg in a wrong place: 4 to 20 mm to a side, turned, leaning, or pressed on the plate. It
  records only the correction, so a policy never learns the mistake. Record them into their own folder.
- **Train with both of the robot's cameras.** The wrist camera can't see the peg when a trial starts, and the top camera can.
- **Evaluate with seeds under a million.** The demonstrations use seeds from a million up, and the recoveries from two million up.

## Robots

`yam()` is the I2RT YAM with its `linear_4310` gripper and a RealSense D405 on the wrist. The model comes from
[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/i2rt_yam) under the MIT licence, and it installs with this package. It
stands where [our setup](../experiments/two-yam-arms/experiment.toml) puts the left arm.

A second D405 is the robot's top camera. It sits where I2RT's
[station model](https://github.com/i2rt-robotics/i2rt/tree/main/i2rt/robot_models/station/yam_station_linear_4310_d405) and the ABC simulator put it: midway
between the two arms, 166 mm behind their bases, 954 mm above them and tilted 60° down. It belongs to the robot, so a policy may always use it. MÖBIUS's own
overhead camera is for the experiments that allow it.

The gains are the model's own, so the arm gives way by 1 to 2 mm under a load. The holes have 1.0 to 1.5 mm of clearance, so a policy has to correct for it.

To use another arm, describe it with `mobius_sim.Robot`: its MuJoCo file, its joints, its gripper, its cameras and where it stands.

## Two arms, in ABC's layout

`TwoArmEnv` runs the same trials with two YAMs, one on each side of the middle. Its numbers follow [ABC](https://abc.bot)'s simulator and policies,
so an ABC policy can drive it and its demonstrations can fine-tune one.

```python
env = gym.make("mobius/fmb-insertion-two-arms-v0")                       # also drop-through-two-arms-v0 and maze-two-arms-v0
abc_env = mobius_sim.AbcObservation(env)                                   # observations as ABC's simulator gives them
```

| | |
|---|---|
| Action and `agent_pos` | `[left joint 1-6, left gripper, right joint 1-6, right gripper]`, 30 times a second |
| Grippers | From 0 (closed) to 1 (open), as in ABC. The one-arm environment counts the other way. |
| `pixels` | `top`, `left` and `right`: the top camera and the two wrist cameras, with ABC's names |
| `AbcObservation` | `state`, `images` as (3, H, W), `prompt`, `masks` and `camera_timestamps` |
| Spacing | Each base stands 150 mm from the middle, as in [our setup](../experiments/two-yam-arms/experiment.toml). `spacing=mobius_sim.env.ABC_SPACING` stands them 310 mm out, as in ABC. |

ABC's arm model is the same I2RT model as ours, with the same links and the same joint zeros. Its wrist camera sits a little differently on the wrist.

Either arm may do the task. The scripted arm drives the left one, which stands on belt A's side. `env.both(action)` turns its one-arm action into
the 14 numbers. At our spacing it finished all 18 trials in a check, 6 on each plate. Its plans suit our spacing only.

## Bottles on the flat top

`mobius_sim.BottlesScene` puts MÖBIUS's flat top on and sets it up like the scene that ABC's policy trained in: two YAMs, white walls, a bin and water bottles.
A scripted arm brings the bottles up from the belt and lays them out, and then a policy puts them in the bin. ABC's released policy does it in 36 of 40 trials.
[experiments/abc-bottles](../experiments/abc-bottles/README.md) has the results, the limits and how to run it.

## Work on the simulation

```sh
uv run --python 3.12 --group dev python tools/run_scripted.py --trials 6
uv run --python 3.12 --group dev pytest tests/test_sim_env.py
```
