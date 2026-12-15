# Where a Franka stands at MÖBIUS

This study asks where a Franka Research 3 should stand on its wing, and which hand and wrist camera let it do every MÖBIUS move. It uses the
simulation's own belt, plates and holes, plus the tabletop round the loop and the camera post. [`tools/franka_reach.py`](../tools/franka_reach.py)
runs it in about 5 minutes on an 18-core laptop.

## The answer

**A Robotiq 2F-85 with the ZED Mini mounted 40 mm up the wrist does every move from 329 of 360 base places.** That is DROID's gripper and camera.
80 of those places stand level with the tabletop, where [the wing standard](wing-standard.md) puts a wing's top.

**The base can stand on the robot's centre line, 600 to 800 mm from the loop's middle,** level with the tabletop. The first sketch of the Franka wing puts it at
X = −600, Y = −50. The places beside that, at X = −600 with Y = −60 or 0, do every move. Moving the base 120 mm further out gives the joints about twice the room, with a median of 39° to their limits
in place of 18° to 23°. It also puts more load on the wing.

**The stock Franka Hand also works, if the wing's top replaces the tabletop strip in front of the robot.** Then it does every move from 277 places.
With the strip in place, no base place does every pick.

## Why the hand and the camera matter more than the base

Every hole and every maze move works from almost anywhere. The picks set the limit. A peg on belt A is grasped 38 mm above the belt, in a slot
between two things at wrist height:

- **The tabletop's edge,** 91 mm from the belt's middle on the robot's side.
- **The plate's edge,** 59 mm from the belt's middle on the turntable's side.

A Franka's wrist and hand must fit in that slot, turned the way the peg needs. The ZED Mini is 124.5 mm long, so beside the fingers it hits
the plate or the tabletop for most turns. Higher up the wrist, it rides above both. The Franka Hand is 200 mm across, so it only fits along
the belt unless the strip is gone.

| Setup | Places that do every move (of 360) | FMB starts it can do | Maze moves |
|---|---|---|---|
| Robotiq 2F-85, ZED Mini beside the fingers | 0 | 72% to 91% | 93% or more |
| **Robotiq 2F-85, ZED Mini up the wrist** | **329** | 93% or more | 93% or more |
| Franka Hand, ZED Mini beside the fingers | 0 | 52% to 97% | 53% or more |
| Franka Hand, ZED Mini beside the fingers, strip cut away | 277 | 60% or more | 67% or more |

The columns give the range over every base place in the sweep. The far corners of the sweep cause the low ends.

## What it checks

- **The arm** is MuJoCo Menagerie's `franka_fr3` at commit c78175e, under the Apache 2.0 licence. The Franka Hand is Menagerie's, from
  `franka_emika_panda`. The Robotiq 2F-85 is Menagerie's `robotiq_2f85`.
- **The ZED Mini** is a 124.5 × 30.5 × 26.5 mm box on the wrist, across the fingers. "Beside the fingers" puts its middle 75 mm (Robotiq) or
  55 mm (Franka Hand) from the hand's axis and 25 mm past the flange. "Up the wrist" puts it 75 mm out and 40 mm before the flange. Neither is a
  measured bracket.
- **The picks** copy the scripted arm: the fingers close 22 mm down a peg, come from straight above or on a slant, slide the peg along the belt
  clear of the plate and lift it to 400 mm. There are 15 starts over the area where trials start, at every turn of the peg.
- **The insertions** lower a peg from 100 mm above each hole until it is 20 mm in, on the FMB plate and the maze plate. A peg counts only if
  the hand closes on the same faces for the pick and for its hole.
- **The maze moves** go 20 mm to each side of each maze hole, just above the plate.
- **A pose counts** when every joint is 5° inside its limits, no link touches another, and the whole robot stays 5 mm from the scene.
- **The base places** span X = −840 to −480 mm, Y = ±240 mm and heights 244 to 394 mm. The base faces +X. At X = −480 its front edge meets the
  wing's inner edge.

It solves poses only, so a dynamic run in the simulation comes next, once the wing and the hand are chosen.

## Run it

```bash
git clone --filter=blob:none --no-checkout https://github.com/google-deepmind/mujoco_menagerie menagerie
git -C menagerie sparse-checkout set --no-cone franka_fr3 franka_emika_panda robotiq_2f85
git -C menagerie checkout c78175e
uv run --python 3.12 python tools/franka_reach.py menagerie franka_reach.json
```
