# MÖBIUS Mini in simulation

Load MÖBIUS Mini in MuJoCo: the four moving belts, a Franka FR3 Duo on its bench, three cameras and three pegs that ride.

![MÖBIUS Mini in simulation, with two Franka arms over the belts](img/sim-mini.webp)

## Start

```sh
pip install "mobius_assets[sim] @ git+https://github.com/UW-Allen-School-Robotics/mobius"
python -m mobius_sim.mini                          # opens MuJoCo's viewer
```

```python
import mujoco
import mobius_sim

m, d = mobius_sim.mini_scene()                     # the model and its data, with the arms at their start
mujoco.mj_step(m, d)
```

| Option | What it does |
|---|---|
| `arms=False` | Leaves out the Duo and its bench |
| `pegs=["hexagon-peg"] * 4` | Puts these objects on belts 2, 3 and 4. They are names from [the simulation models](sim-assets.md). |
| `speed=0.076` | Sets every belt's speed in metres a second. It is 0.05 if you leave it out. |

`mobius_sim.mini_spec()` gives the same scene as an `MjSpec`, so you can add your own robot before you compile it. `mobius_sim.mini.set_belt_speed(m, 0.03, belt="A")`
changes one belt while the simulation runs, and `mobius_sim.mini.belt_pose("A", along=0.2)` says where to put something on a belt.

There is no task and no score yet.

## The files

They are in `src/mobius_sim/mini`, and they need no Python.

| File | What it holds |
|---|---|
| `scene.xml` | The whole scene. Open it with `python -m mujoco.viewer --mjcf=scene.xml`. The belts run at once, and **Load key** puts the arms at their start. |
| `loop.xml` | The belts alone, with the corners, the low walls, the frame, the camera post and the control box |
| `duo.xml` | The two arms on their mount |

**How the belts move:** each belt uses MuJoCo's `surfacevel`. Its surface moves and its shape stays in place.

## Names

| What | Name |
|---|---|
| Cameras | `loop/overhead`, `duo/left/wrist_cam` and `duo/right/wrist_cam` |
| Arm joints and their actuators | `duo/left/fr3_joint1` to `duo/left/fr3_joint7`, and the same for `right`. An actuator takes the joint's angle in radians. |
| Grippers | `duo/left/hand/actuator8` and `duo/right/hand/actuator8`, from 0 (closed) to 255 (open) |
| Between the fingertips | The sites `duo/left/fingertips` and `duo/right/fingertips` |
| Pegs | `peg_1/round-peg`, `peg_2/hexagon-peg` and `peg_3/rectangle-peg` |
| Belts | `loop/belt_A`, `loop/belt_2`, `loop/belt_3` and `loop/belt_4`, in the order of the ride. Belt A is beside the robot. |

The frame is MÖBIUS's own. The origin is the middle of the loop on the board's top face, the robot stands at -X, and up is +Z.

## What rides well

- **The hexagon and rectangle pegs ride lap after lap.** One lap takes about 40 seconds at 0.05 m/s. They fall over at the first corner and ride on their sides.
- **The round peg rolls in place.** It falls over too, and then it rolls back as fast as the belt climbs. The other pegs get past it.
- **Size matters at the corners.** Blocks of 60 x 40 and 80 x 50 mm rode all 30 of 30 laps, and a 75 mm cube got stuck in 6 of 30.

## Before you use it

- **Set the friction to match your own belts.** It starts at 0.8 on the belts, which is assumed. Everything else has 0.25, and a peg that touches it slides at the peg's own 0.4.
- **Use a timestep of 2 ms or less.** `scene.xml` sets it.
- **The wrist cameras' places are assumed.** Each one is a box the size of a ZED Mini, 75 mm beside the hand. It touches nothing.
- **Bought parts are plain boxes.** The Duo's mount is a block and a post, and its angles come from Franka's own description of the mount.
