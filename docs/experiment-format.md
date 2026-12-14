# The experiment file

One file describes a whole experiment: the quadrants, the objects, the task order, the robot, its cameras and where everything stands. Another lab can read
it and set up the same test.

[Our own two-arm setup](../experiments/two-yam-arms/experiment.toml) is a full example. It describes the setup as designed, and nothing in it has been
measured yet.

```sh
uv run --python 3.12 python tools/experiment.py check experiments/two-yam-arms   # says what is wrong or missing
uv run --python 3.12 python tools/experiment.py lock experiments/two-yam-arms    # pins it to exact designs
uv run --python 3.12 python tools/experiment.py map experiments/two-yam-arms     # draws the setup from above
```

## The file has three parts

| Part | What it describes | Must it match to share a scoreboard table? |
|---|---|---|
| Test | Quadrants, objects, task order, belts, time limit, trials, tabletop | Yes, all of it |
| Robot | Arms, grippers, cameras, positions and policy | No. The file records it, so people can compare setups. |
| Machine | Which MÖBIUS ran it, its software and its calibration | No |

At the top, `name` and `by` say what the experiment is and who runs it. `runs_on` is `"real"` or `"sim"`, and each has its own scoreboard. `seed` fixes the
random choices, so you can repeat them.

## The test

Name a test from `catalog/tests/` with `use_test = "peg"`, or write your own:

```toml
[test]
quadrants = ["fmb-quadrant", { plate = "drawer-quadrant", task = "drawer-hold" }, "screw-quadrant", "blank"]
objects = { round-peg = 2, hexagon-peg = 2, headless-screw = 3 }
turning = "random"
belt = { pick_mm_s = 0, rest_mm_s = 50 }
time_limit_s = 60
trials = 400
may_use = ["task"]
tabletop = false
```

| Setting | What it means |
|---|---|
| `quadrants` | Four places. The first faces the robot, and the rest go anticlockwise from above. Use `"blank"` for an empty one. A plate that only holds things takes a place and has no trials. Name the task when a plate has more than one. A plate that covers the whole turntable is the only one in the list: `["trapped-maze-deck"]`. |
| `objects` | How many of each object ride the belts |
| `turning` | `"same"` keeps the first quadrant in front. `"in order"` and `"random"` change it each trial. `"robot"` lets the robot ask for each turn. |
| `belt` | The speed of the belt while the robot picks, and the speed of the others, in mm/s. If the robot controls the belts, `rest_mm_s` is the top speed. |
| `may_use` | What the robot receives: `"task"`, and `"camera"`, `"events"`, `"table"`, `"belts"` or `"ask"` if you add them |
| `tabletop` | Whether the optional tabletop is fitted |
| `inserts` | Inserts in the tabletop, each with its `id` from `catalog/inserts/` and its `slot` |
| `tools` | Tools the robot may pick up, each with its `id` from `catalog/tools/` and its `place` |

If the robot can ask about a part, fit the `reader-quadrant` or the `reader-insert` and list what the robot may learn. Name each part as you [enrolled it](parts-api.md), by its object and its number:

```toml
[test.facts]
round-peg-07 = { goes_to = "lid-quadrant" }
round-peg-08 = { goes_to = "shapes-quadrant", handle_with = "care" }
```

## Each test has a code

The checker turns the test into exact designs and gives it a code, such as `MB-43SK0`. The same code means the same test. Changing a quadrant, a count, a
speed or the time limit gives a new code. Changing the name doesn't.

The code also covers the shape of every plate and object, through a fingerprint of its CAD. Saving the same shape again keeps the fingerprint. Changing a hole
changes it, so old scores never mix with a new design.

## Positions

All positions are in millimetres and degrees, in one frame. The origin is the middle of the four belts, on top of the table's shelf. Z points up. The robot stands on
the -X side and faces +X, so +Y is on its left.

```toml
[[robot.arm]]
id = "left"
model = "I2RT YAM"
gripper = "I2RT linear_4310"
side = "front"                                   # or "back", for a second robot across the table
base = { x = -490, y = 150, z = 250, yaw = 0 }   # the middle of the arm's base
known = "design"                                 # or "estimated", or "measured"

[[robot.camera]]
id = "top"
model = "Intel RealSense D405"
on = "scene"                                     # or the id of the arm that carries it
at = { x = -656, y = 0, z = 1204 }
look_at = { x = -105, y = 0, z = 250 }
image = [640, 480]
fps = 30
fov_deg = 73                                     # across the width of the picture
known = "design"
```

- **A wrist camera** names its arm in `on`. Its `at` and `look_at` are in the frame of that arm's last link, so they stay true when the arm moves.
- **`known` says how you know a position.** The checker lists every position that nobody has measured.
- **MÖBIUS's own camera isn't in the file,** because it stands in the same place on every MÖBIUS.

## Messages and missing parts

Two optional blocks at the top level say how MÖBIUS reaches you, and what a run does when [a part goes missing](parts-api.md#what-möbius-tells-you). They don't change the test's code.

```toml
[notify]
webhook = "https://chat.example.org/hooks/robot-lab"
on = ["fault", "parts", "ended"]

[census]
when_missing = "ask"       # or "go_on" or "wait"
if_no_answer = "wait"      # or "go_on" or "end"
after_min = 30
```

## The lock

`lock` writes `experiment.lock` beside the file before a run starts. It holds the test with the fingerprint of every design, its code, the robot and the
machine. The scoreboard refuses a run if the file or the lock changed afterwards.

## The score

`tools/score.py` reads the run's log and works out the score. Each task in the catalog lists its steps and what sees each one, so a failed trial still shows
how far the robot got. [The leaderboard draft](leaderboard.md) explains the numbers.

## Planned

- **MÖBIUS checks the file against the table.** Printed markers on the quadrants and inserts let its camera see what is fitted. The tag readers count the
  objects on the belts. It refuses to start when the file is wrong.
- **MÖBIUS writes the machine part itself,** so nobody has to copy its number or its calibration.
