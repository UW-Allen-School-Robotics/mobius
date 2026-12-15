# The plate standard, version 1

Every task plate that follows this page fits every MÖBIUS. `tools/check_plate.py` checks a STEP file against it.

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
| Space above | From 120 mm out to the edge, up to 100 mm above the underside. A loose tool may stand up to 115 mm above it. |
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
| Space above | From the hub plate up to 100 mm above the underside |

The camera head comes off once to fit such a deck.

**When the standard changes,** it gets a new number. A plate keeps the number it was designed to, and the catalog shows it.
