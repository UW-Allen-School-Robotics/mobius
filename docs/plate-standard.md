# The plate standard

Every task plate that follows this page fits MÖBIUS. `tools/check_plate.py` checks a STEP file against it.

- **Version 1** has the quadrant and the one-piece deck. They fit every MÖBIUS.
- **Version 2 adds [wide plates](#wide-plates-version-2).** They cover any number of quadrants, pass bigger parts and may reach past the turntable's edge. They need the open hub and the wide chute.
  Every version 1 plate fits that machine too, with a filler in the hub's window.

## Quadrants and decks, version 1

**The frame.** Sizes are in millimetres. The origin is the turntable's centre, on the plate's underside. The robot stands on the −X side,
and Z points up. A quadrant sits in front of the robot, over the blank.

| What | Size |
|---|---|
| Outline | A quadrant is a quarter of a 390 mm circle, and each straight side stops 0.5 mm short of the seam. A deck is the whole circle. |
| Thickness | 10 mm |
| Holes | A part drops at X = −154, and at Y = +48, 0 or −48. The chute's opening under the holes is 44 mm wide. |
| Longest part | 60 mm |
| Roof | A fixed roof may cover a hole if the space under it is open to 70 mm above the underside, so the longest part can stand there. The entry's `way_in` says how a part gets in. |
| Passive plate | A plate that only holds things stays closed over the chute, so no part can fall through. The entry's `passive` says what the plate is for. |
| Plate with no drop | A plate whose tasks all score without a part going through it may stay closed over the chute. A dial that reads its own angle is one. Such a task has no `path` lever. |
| Space above | From 120 mm out to the edge, with no height limit |
| Space below | Down to 14 mm below the underside, around the holes at Y = 0 and −48. Nothing may hang down anywhere else. |
| Flat ring | The underside stays whole from 188 mm out to the edge. |
| Fixings | Everything within 120 mm of the centre stays as it is in the blank. |
| Print bed | A quadrant measures 195 × 195 mm on the bed. |

**A deck** has the same holes and the same space on all four sides.

**A deck can replace the raised middle.** Then it fills the middle of the turntable and bolts to the hub itself. Its entry says `replaces = "raised middle"`, and the
check looks at the hub instead of the blank's fixings:

| What | Size |
|---|---|
| Camera mast | A hole 44 mm across in the middle |
| Hub plate | Nothing below Z = 4, out to 126.5 mm from the middle |
| Pins | Eight holes for 6 mm pins that stand 3.5 mm over the hub plate, at (±100, ±40) and (±40, ±100) |
| Screws | Four M4 threaded inserts from below, at (±45, 0) and (0, ±45) |
| Space above | From the hub plate up, with no height limit |

The camera head comes off once to fit such a deck.

## Wide plates, version 2

The open hub has a window under each quadrant. A wide plate fills the windows that it covers, and the windows hold it in place. Two thumbscrews in each quadrant hold it down, and it has no pins.

| Kind | Covers | Thumbscrews | How it goes on | Blank |
|---|---|---|---|---|
| `wide-quadrant` | One quadrant | 2 | It slides in from outside | `site/files/blank-wide-quadrant.step` |
| `wide-half` | Two | 4 | It slides in at 45° to the two windows | `site/files/blank-wide-half.step` |
| `wide-three-quarter` | Three | 6 | It comes down from above, after the camera head and the raised middle come off | `site/files/blank-wide-three-quarter.step` |
| `wide-deck` | All four | 8 | As for three | `site/files/blank-wide-deck.step` |

The first quadrant faces the robot, at −X, and the others follow it round to −Y. `site/files/open-hub/` has the hub and the raised middle that stand round each kind, so you can design against them.

**What to keep from the blank:**

| What | Size |
|---|---|
| Plugs | The underside's shape within 126.5 mm of the centre, up to Z = 4. Holes may go anywhere in a plug from X = −176 to −91 and Y = −65 to +65. |
| Inner edge | The edge that goes under the raised middle, from X = −80 inward |
| Thumbscrews | The 5.8 mm holes at X = −87, Y = ±74.2, and the flat round each one, 18 mm across. Leave room for fingers: 17 mm across, from the plate up to Z = 39, open on at least one side. |
| Flat ring | The underside stays whole from 188 mm out to the edge |
| Seams | Each straight side stops 0.5 mm short of its seam |

**Where parts drop:** X = −176 to −96 and Y = −65 to +65, in any quadrant. Put an opening over a light beam, at Y = +46, 0 or −46. A 75 × 75 × 66 mm block passes the front chute.

**How far a fixture may reach:**

| Where | Limit | Why |
|---|---|---|
| Up | None | Only the camera post stands over the turntable |
| Over the raised middle | From 26 mm above the underside, and 28 mm or more from the centre | The middle is 25.4 mm high |
| Over a neighbour | From 26 mm above the underside | A thumbscrew's head ends at 21 mm. The neighbour has to be low there, and your plate comes off first. |
| Past the edge | Out to 310 mm from the centre, from 15 mm above the underside. Beyond 245 mm, stay under 139 mm. | The white flat top lies below, and the stowed arms' fingertips are above |
| Over the belt pick | Nothing past the edge at X = −340 to −140 and Y = 100 to 300, in any of the four positions | The arms pick from the belt there |
| Below | The same space as a version 1 quadrant | The chute's cover |

A plate that reaches past the edge turns only while the arms are stowed.

- **A plate for the standard machine only** may reach past the edge at any height above its own underside. Its entry says `machine = "standard"`.
- **Save a plate with moving parts as it stands while the turntable turns.** A floor that opens is shut, and an arm on the plate is folded. The plate's own page says how far they move.

## When the standard changes

**When the standard changes,** it gets a new number. A plate keeps the number it was designed to, and the catalog shows it.
