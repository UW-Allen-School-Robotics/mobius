# A leaderboard for MÖBIUS

The site shows the board
with its first three tests, and [the experiment file](experiment-format.md) describes each entry.

## What MÖBIUS makes possible

Most robot leaderboards compare a few dozen tries that a person set up and judged. MÖBIUS resets and scores itself, so one entry can hold
hundreds of tries in a row. That makes the scores steadier, and it measures how long a robot keeps going without help.

## Who can enter

Any lab with a MÖBIUS can enter. The board shows how well each score is proven, and it works the score out from the run's log.

## Every test is a list of steps

Counting only finished tasks works for a short test. It hides too much in a long one, because a robot that fails at the last step looks the
same as one that fails at the first. So every test lists its steps, and MÖBIUS scores each one.

| Test | Steps | Plates |
|---|---|---|
| Drop | Pick the part. Drop it through its hole. | Shapes quadrant |
| Peg | Pick the part. Put it through the deep hole. | FMB quadrant |
| Screw | Pick the screw. Catch the thread. Turn it through. | Screw quadrant |
| Long task | Fill the kit. Set the parts in the bench. Join them. Push the finished piece through the checker. | Kit, tools, bench and checker quadrants |

The first three can open the board. The long task joins when its quadrants exist. Each test fixes the plates, the lever settings and the
number of tries. A harder version is a new test, and it never replaces an old one.

## The main score is progress

**Progress is the average share of the steps that a robot completes, over all its tries.** A try that gets through three of four steps counts
75%. A finished try counts 100%.

- **Steps count in order, and each one counts once.** A robot can't earn more by repeating an easy step.
- **Progress sets the order on the board.** The finished share stands beside it.
- **Robots whose 95% ranges overlap share a place,** so the board never claims a difference that the tries don't show.

Here is why it matters, with invented numbers. Robot 1 finishes 34% of its tries and Robot 2 finishes 30%. But Robot 1 often fails at the
second step, and Robot 2 usually reaches the last one. Their progress is 55% and 75%, so Robot 2 goes first.

## What stands beside it

| Number | What it tells you |
|---|---|
| Finished | The share of tries that completed every step |
| Where it stops | The share of tries that got as far as each step. This shows what to work on next. |
| Recoveries | How often the robot made a mistake and then completed the step without help |
| Time | Minutes for each finished piece |
| Turns | For a long task, how many times the robot turned the table compared with the fewest it needs |
| Tries between helps | How long it runs before a person has to step in |

**Short tests run 400 tries.** Telling a 60% robot from a 70% robot takes about 360 tries each, by LeBox's estimate (arXiv 2612.02474). A long
task can run fewer, because each try gives several results.

## Each robot gets a profile

One overall number would hide what a robot is good at. So each robot also has a profile with five skills: place, insert, turn, two arms and
long tasks. Each skill has levels, from easy to hard. A robot clears a level when it finishes at least 80% of its tries and the low end of its
range is above 70%.

## What MÖBIUS can see

| Step | What sees it |
|---|---|
| A part goes through a hole | The light beam and the tag reader |
| The robot shows that it has the right object | [A scan](api.md#tasks-with-a-scan) on the robot's own reader |
| The table turns and locks | The wedge's switch |
| The finished piece goes through the checker | The light beam, and the tags of all its parts |
| A part leaves the belt, or sits in the kit or the bench | The overhead camera |
| A tool leaves its socket and comes back | The overhead camera |
| A trapped peg goes into its maze and moves along it | The overhead camera. No beam or reader can see it there. |

The camera steps need software that finds parts in the picture.

## Simulated runs have their own board

A simulated run uses the same file and the same tests. It stands on a separate board, because simulated and real scores aren't the same thing.

## Three levels of proof

| Level | What it means |
|---|---|
| Reported | The lab shares the full run log and the video. |
| Checked | Someone else compares a random sample of tries with the video. |
| Repeated | The same robot software gets the same result on another MÖBIUS. |

The board shows the level beside each score. Every entry starts as Reported. Add `proof.toml` with `level`, `by` and `link` to raise it.

## What keeps it fair

- **A score names its setup.** The optional tabletop changes what an arm can reach, so runs with it and without it are different tests. Each test has a code, and the
  code changes when any condition changes.
- **Every try counts.** A run gets its number before it starts, and it can't be shortened or replaced by a better one.
- **The board works out the score.** The lab sends the log, and a script counts the successes. Nobody types in a score.
- **Each MÖBIUS proves itself first.** Before a run, a person drops every part through every hole ten times. The sensors have to count all of them.
- **An entry names its robot and its training.** It says whether the robot trained on the same plate.
- **New plates test new skill.** From time to time, a plate that nobody has seen joins the board on a fixed date.

## A second score, on new setups

Robots can memorize a task. MÖBIUS can change the task between tries, so each test will get two scores: one on setups the robot trained on, and
one on setups it has never seen. The gap between them shows how well its skills transfer.

- **The setup changes.** The parts arrive in a new order, and the table stops at a new angle. New [mazes](maze.md) and new parts join the test.
- **MÖBIUS controls any moving target.** The robot has to see the motion with its own sensors. Letting the robot turn the table is a separate test.
- **The new setups stay secret until the test,** and they change each round.

Every test still runs on one tabletop. To show that a skill works elsewhere, a lab trains on MÖBIUS and then tests the robot somewhere else.

## How someone enters

1. Choose a test on MÖBIUS, and press start.
2. MÖBIUS saves one folder with `experiment.toml`, `experiment.lock` and `log.jsonl`.
3. Add the folder to `results/` and open a pull request. The video can live anywhere public.
4. The build checks the folder, works out the score and updates the board.

## What can come later

- **A hosted MÖBIUS** that runs other labs' software overnight.
- **A head-to-head board** for tests where two robots play each other.

## What has to happen first

1. Someone builds the first MÖBIUS, and its sensors count correctly.
2. The controller writes the run log in a fixed format.
3. We run a scripted robot and a person driving the robot, so the board opens with a low mark and a high mark.
