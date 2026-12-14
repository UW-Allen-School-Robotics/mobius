# The insert standard, version 1

An insert drops into a cut-out in the optional tabletop and sits level with it. `tools/check_insert.py` checks a STEP file against this page. The tabletop
is still a sketch, so these sizes can change. If they do, the standard gets a new number.

**The frame.** Sizes are in millimetres. The origin is the insert's middle, on its underside. Z points up, and the finger notch faces the robot at −X. An
insert is square, so it can stand in a cut-out any of four ways.

| What | Size |
|---|---|
| Cut-out | 120 × 120 mm, with corners of 8 mm radius and a ledge 8 mm wide |
| Outline | 119 × 119 mm, with corners of 7.5 mm radius |
| Rim | 6 mm thick. It rests on the ledge, level with the tabletop. |
| Yours to design | The middle 102 × 102 mm, up to 100 mm above the tabletop and down to 100 mm below it |
| Finger notch | 22 mm wide and 20 mm deep. A design that a hand can lift some other way may leave it out. |
| Fixing | None. Gravity and the ledge hold it. A heavy load can clamp itself from below. |

**Inserts are extras.** Every task has to work on the turntable alone, because many labs won't fit the tabletop.

**An insert doesn't reset itself.** A task that uses one ends with the robot putting everything back.
