# Report cards

A report card says how much MÖBIUS has to change to run somebody else's tasks or objects, and how each scene would return to its start. The site shows
the cards under "Can MÖBIUS run it?".

Each card is one file, `catalog/published/<name>/card.toml`. `catalog/changes.toml` holds the changes, the levels and the reset methods that every card
shares. `build.py` checks the cards, and it works out every level and every count. Nobody types one in.

## How to grade a release

1. List its tasks, the objects that each task moves, and its table, cameras and arms.
2. Measure the objects from the release's own files when they exist.
3. For each task, name the changes that MÖBIUS needs. Leave the list empty when the standard machine runs it.
4. Name the cheapest way that the scene returns to its start. Two steps in a row are fine, such as `["recycled", "self"]`.
5. When one test or one measurement would decide it, say so with `open` instead.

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
```

For a real robot, use `level = "tested"` and `run`, the name of the run's folder in `results/`.
