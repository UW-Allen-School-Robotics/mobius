# Let the robot turn the table

**This is a draft to discuss.** The controller isn't built yet, so nothing here runs. It is one part of [the MÖBIUS API](api.md), and an experiment
allows it with `may_use = ["task", "table"]`.

## The idea

Today MÖBIUS decides when the turntable turns. If the robot can ask for a turn, the four quadrants become four places in one long task. A
robot can collect parts on one quadrant, fetch a tool from the next and do the work on a third. It has to plan its turns, because only one
quadrant is in front at a time.

## The calls

The robot's computer talks to MÖBIUS over the network. Four calls turn the table, and one ends the trial:

| Call | What it does |
|---|---|
| `table.state()` | Says which quadrant is in front, whether the deck is locked and what each quadrant is called |
| `table.turn_to("tools")` | Asks for a quadrant by name. The answer is yes, or no with a reason. |
| `table.turn_by(1)` | Asks for quarter turns: 1 is anticlockwise from above, -1 is clockwise and 2 is halfway round. Use it for a plate that covers the whole deck. |
| `table.wait_until_locked()` | Returns when the wedge has locked the deck, so the holes are still |
| `trial.done()` | Says that the robot believes the task is done. MÖBIUS still decides the outcome. |

```python
cell = mobius.connect("mobius.local", key=ROBOT_KEY)
table = cell.table

place(part, table.slot("kit", 1))      # put the first part in the kit
robot.hold_clear()                     # move both hands out of the way
table.turn_to("tools")                 # this call says that the hands are clear
table.wait_until_locked()
pick("driver")
```

**A robot that can't call functions can still ask.** The same five calls can sit behind a button that the robot presses, or a spoken word list.
That keeps the test open to every kind of robot.

## When MÖBIUS says no

| Reason | What the robot should do |
|---|---|
| `hands_not_clear` | Move its hands away from the deck, then ask again. |
| `part_in_hole` | Push the part through or take it out. A part halfway in would hit the chute. A part that stands inside the plate and reaches nothing below it doesn't count. |
| `deck_is_moving` | Wait until the deck locks. |
| `other_robot_busy` | Wait for the robot on the other side. Both sides share one deck. |
| `not_in_this_test` | Go on without turning. This test turns the deck by itself. |

The overhead camera checks the hands and the holes before every turn. A refused call costs time and nothing else.

## What happens on a yes

1. MÖBIUS sends `moving`, and 2 seconds later a small servo pulls the locking wedge out.
2. The motor turns the deck the short way round.
3. The wedge drops into the next notch, and its switch clicks.
4. MÖBIUS sends `ready`, and it writes the turn in the log.

## Four kinds of quadrant for a long task

A lab with the optional tabletop can also put the kit, the tools and the bench in its inserts. The task has to work either way.

| Quadrant | What it holds |
|---|---|
| **Kit** | Pockets that keep the collected parts in order |
| **Tools** | Holsters, such as one for a driver |
| **Bench** | A fixture that holds the work still |
| **Checker** | A track that only a finished piece can cross |

**The checker does the scoring.** A plain hole can't tell a finished piece from its loose parts, because anything that fits the whole also fits
each part. So the robot pushes the piece along a track in a sliding frame. A finished piece rides over a dip on its block. A loose or
half-screwed part sits too low, and a solid step stops it. The assembly quadrant in the catalog is this checker.

**The belts do the reset.** The finished piece rides round and comes back. The task is then to take it apart, and each loose part goes through
its own plain hole, which is too small for a finished piece. With two robots, one side builds and the opposite side takes apart.

## How to score a long task

- **Steps done in order.** Each step that the sensors can see earns credit, so a robot that gets halfway scores more than one that stops early.
- **Finished pieces per hour.**
- **Turns used.** A robot that plans well needs fewer turns.

## How it gets harder

1. MÖBIUS turns the deck, and the robot only does the work in front of it.
2. The robot asks for each turn, and the order is given.
3. The robot chooses the order.
4. The quadrants start in a random order, and the robot has to look for the right one.

## Still open

1. **Whether the checker works in plastic.** It passes its checks in CAD, and nobody has printed it.
2. **Whether one reader can read several tags at once** as a piece slides past.
3. **How two robots share the deck.** The simplest rule is that the deck turns only when both agree.
4. **How far each arm reaches.** An arm may reach part of the quadrant beside the front one. That changes how many turns it needs.
