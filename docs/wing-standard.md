# The wing standard, version 1

A wing is anything that bolts to the side of the MÖBIUS table: a robot's mount, a work surface, a tool rack. This page says what the table offers, so
that anybody can design one. The space beyond the joint is yours.

![What a wing meets](img/wing-standard.png)

**The frame.** Sizes are in millimetres. The origin is in the middle of one side of the table, on the uprights' outer face and level with the shelf's top. X points away from the table, Y runs along the side, and
Z points up. All four sides are the same, apart from the bolts' height.

## The joint

| What the table has | Where |
|---|---|
| Two uprights, with flat aluminium faces 48 wide | X = 0, Y = ±361, from Z = 0 to Z = 264 |
| Four M10 threads, at the table's two ends | Y = ±361, Z = 48 and 240 |
| Four M10 threads, at its two long sides | Y = ±361, Z = 24 and 216 |
| Two 14 mm holes for pins | Y = ±361, Z = 144 |
| A raised rim round each thread | 18 across, up to 1.5 proud of the face |

| What a wing brings | Size |
|---|---|
| Two pins | 13.8 across, reaching 2.3 into the table. One is round. The other is only 10 wide along Y, so the two never fight. |
| Four M10 bolts | They reach 12 to 18 past the table's face |
| Bolt slots | From Z = 24 to 48 and from Z = 216 to 240. A wing with slots fits all four sides. |
| A gap | 2 between the wing and the uprights, for the raised rims. A printed plate fills it and carries the pin. |

**The pins set the place, and the bolts clamp it.** So a wing goes back to the same spot every time, and a robot keeps its calibration from the table.

## Where it stands

**A wing stands on the shelf, beside the notch.** Each end of the shelf has a notch in the middle for robots that walk or drive up. The two strips beside it carry the wing's weight.

| | |
|---|---|
| The strips | Y = ±336 to ±406, from X = 8 to X = 224, at Z = 0. A steel leg runs under all of each strip. |
| The notch | 672 wide, from X = 8 outward. It is open down to the floor. A wing may hang into it, because a wing and a robot on the floor never share an end. |
| Along the long sides | There is no strip, so the bolts carry the wing |
| Foot bolts, an option | One M8 bolt through each outer foot, at X = 175, Y = ±389, into a threaded insert in the shelf. They make the wing about three times as stiff under a strong arm. |
| Legs to the floor | Not needed, so the whole table can still roll on its step-down casters |

## The top

A wing may have any top, or none. One that carries on the work surface follows these sizes:

| | |
|---|---|
| Height | Z = 294, level with the tabletop |
| Inner edge | X = 23 |
| Width | Y = -406 to 406 |
| Low fence | 60 high, 6 thick and 22 in from the edge, round the free sides |

**Stay inside Y = ±406 up to the tabletop's height,** so that a wing on the next side still fits. There is no limit on how far out a wing reaches, apart from its load.

## Its load

| | Design load |
|---|---|
| The joint, with nothing under the wing | 350 N·m, pulling away from the table. It is half of what bends the uprights. |
| At an end of the table | One Franka Research 3 that pushes as hard as it can, with 40 kg low at the table's far legs |
| At a long side | A work surface with a person leaning on it |

**A strong arm needs weight at the far legs.** A tray on the far legs' floor bars takes two 20 kg weights and the arm's control unit, and it stays out of the notch. Count the arm's sideways push as well as its tilt: Franka's manual
gives 300 N and 280 N·m, and the push acts about 1 m over the floor. With the weights, the table holds 1.6 times everything at its peak at once.

A heavier wing may add its own feet or more weight low on the table.

![The notched table from above](img/notched-table.png)

## Three wings that follow it

| Wing | What it carries |
|---|---|
| YAM wing | Two YAMs, 490 from the loop's middle and 150 to each side, with two cut-outs for inserts |
| Franka wing | One Franka Research 3 or Panda, 720 from the loop's middle and on the centre line. It uses the foot bolts and the weights. |
| Blank wing | A plain panel, for more work surface |

A robot that needs no wing uses the notch, or stands beside the table.

## What a shared wing contains

It follows the plates and the inserts: one folder with `entry.toml`, `wing.step` and the print or cut files. The entry names the robot, where its base stands
in the frame above, its mass and its hardest push. Open an issue to share your wing, and we'll add a folder for wings to the catalog.
