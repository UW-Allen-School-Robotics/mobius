# Report cards

A report card gives one letter to somebody else's tasks or objects. The letter says how much MÖBIUS helps with them. The site shows them on its Report cards page.

| Grade | What it means |
|---|---|
| A+ | It goes further. The whole card earns an A, and MÖBIUS has tasks of its own that take the same skill further. |
| A | It resets itself. MÖBIUS puts the scene back. |
| B | MÖBIUS helps. The turntable holds its fixture and brings the next one, and a robot or a person still puts the parts back. |
| C | Any flat table would do as well. |
| D | It is hard to repeat. Two trials never start alike, as with cloth, cables or a heap. |
| F | It isn't suited. It has liquids, loose food, or something that each trial uses up. |

The flat top never lowers a grade. A card gets the grade that at least half of its tasks earn.

Each card is one file, `catalog/published/<name>/card.toml`. `catalog/changes.toml` holds everything that the cards share. `build.py` works out every letter and every
count from the facts in a card.

## How to grade a release

1. List its tasks, the objects that each task moves, and its table, cameras and arms.
2. Measure the objects from the release's own files when they exist.
3. For each task, name the changes that MÖBIUS needs. Leave the list empty when the standard machine runs it.
4. Name the cheapest way that the scene returns to its start. Try them in this order: Digital, Driven, Recycled, and then Self or Confederate. Use Recycled when
   the task already drops its parts where they can ride the belts, even if a script could also do it, because the belts cost no robot and no robot time. Two steps in a row are
   fine, such as `["driven", "self"]`.
5. When one test or one measurement would decide it, say so with `open` instead.

## What a grade may rest on

A grade says how little MÖBIUS has to change to hold the task. It may rest only on the limits in `catalog/changes.toml`, and each one says where it comes from:
what fits on the turntable, on the flat top, through the chute and round the belts, and no liquids.

Don't mark a task down for these:

- **The size of a plate.** A plate is only the mount. It can be a quarter, a half, the whole circle or any other share of it, and a fixture can reach past its edge.
- **Its height.** The plate standard has no height limit.
- **The gripper.** A lab brings its own robot. A coin that is hard to pick up here is as hard to pick up at home.
- **The cleaning up.** That belongs in `reset`. A task that a person has to put back is `confederate`.
- **The belts,** when the robot can put the scene back itself. Then the part never has to ride them.

Grade the task, and not the authors' exact layout. You may pack its parts closer together. Say so in `why`, because a policy that was trained on the wider layout may notice.

Grade what holds the task first, and choose the reset afterwards. Count the loose parts too, and not only the fixture.

**One test says whether a task fits the turntable.** Everything that the task needs has to pack with every corner within 310 mm of the middle, on the robot's
side of the mast. Leave 25 mm round each loose thing, so that a finger goes in: the YAM's finger is 22 mm thick, by the arm's own model. Keep things out of the
way of drawers and doors. Where a release varies its sizes or its counts, take the largest. Leave out the distractors, and say so in `why`.

When the sizes are known, put them in `sizes.toml` beside the card, say where they come from, and run `tools/pack.py <card>`. A test checks that the card and the
tool agree.

When you don't know a size, choose the smallest level that is sure to hold it. Use `open` only when no level is sure.

## The file

```toml
name = "ABC"
kind = "Policy, dataset and simulator"
by = "Who made it"
link = "https://abc.bot/"
unit = ["task", "tasks"]
order = 1
graded = "2026-12-15"
how = "published"                          # measured, published or names: what the sizes came from
counted = "What the card counts"
basis = "How you graded it."
says = "One or two sentences that explain the grade."

[[group]]                                  # things that need the same changes for the same reason
items = ["Put plastic bottles in a bin"]
needs = ["flat-top"]                       # from catalog/changes.toml
reset = ["self"]                           # from catalog/changes.toml
why = "The bottles are too long for the belts."

[[group]]
items = ["Put markers in a drawer"]
open = "What would settle it."
```

A task takes the hardest level that its changes reach.

## The facts behind a letter

A group may also say these things, and the letter follows from them. The first line that fits wins.

| In the group | What it says | The letter |
|---|---|---|
| `unsuited = "Why"` | It has liquids or loose food, or each trial uses something up. | F |
| `start = "Why"` | Two trials never start alike. | D |
| `reset` holds only `digital`, `driven` and `recycled` | MÖBIUS resets it. | A |
| `fixture = true` | Something stays put and can ride the turntable, such as a socket, a rack, a drawer or a door. A bin or a basket doesn't count. | B |
| None of these | | C |

`better = { change = "belts", grade = "A" }` says what would raise the group's grade, and to what. The changes are the `[[lift]]` entries in `catalog/changes.toml`. The
card also needs `says`, one or two sentences for the reader.

**For an A+,** the card has to earn an A, and it also names at least two MÖBIUS tasks from the catalog that go further than the benchmark does:

```toml
more = ["set-a-dial", "knob-release"]
adds = "One sentence on what those tasks add."
```

**Two directions aren't a reset.** Some releases have both directions of a task, such as plug in and unplug. The two can take turns, and that saves time, but a failed
trial leaves nothing to undo. Count it as an A only when a dropped part also rides the belts back.

## Marks

A mark says that a robot has done the task. It needs proof.

```toml
[[mark]]
item = "The task's name, as it is in a group"
level = "simulated"                        # environment, policy, trials, successes and date are all required
environment = "The simulator and the scene"
policy = "The policy and its version"
trials = 20                                # count every trial, and include those where the reset failed
successes = 12
date = "2026-12-15"
note = "Anything a reader needs to know."  # optional
home_trials = 20                           # optional: the same policy in the benchmark's own scene. The card then shows both side by side
home_successes = 11
see = "experiments/your-folder"            # optional: the folder here with the scripts and every trial
```

A card can also say what already runs, in one or two sentences: `ran = "..."`, beside `says`.

For a real robot, use `level = "tested"` and `run`, the name of the run's folder in `results/`.
