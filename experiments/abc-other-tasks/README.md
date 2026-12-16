# ABC's four other simulated tasks on MÖBIUS's flat top

[ABC](https://abc.bot) trained its released policy in simulation on five tasks. [abc-bottles](../abc-bottles/README.md) covers the bottles, and this folder covers the other four.
We ran the policy in ABC's own scene and on MÖBIUS's flat top, with no training on MÖBIUS. **The two show no clear difference.** Both are simulations, and
the flat top's measurements come from its design.

| Task | ABC's own scene | 95% range | MÖBIUS's flat top | 95% range |
|---|---|---|---|---|
| Turn mugs right side up | 11 of 20 | 34 to 74% | 20 of 40 | 35 to 65% |
| Load plates into the dish rack | 13 of 20 | 43 to 82% | 23 of 40 | 42 to 71% |
| Sweep up paper scraps | 1 of 20 | 1 to 24% | 1 of 20 | 1 to 24% |
| Hang mugs on the rack, with a stricter judge | 1 of 20 | 1 to 24% | 2 of 40 | 1 to 17% |

ABC's own judge scored every trial except the mug rack's, and every seed counts. This many trials could miss a real gap of 20 points or more. We set the seeds and the number of trials before
the first trial on MÖBIUS. Sweeping got 20 trials there, by a rule that we set for any task where ABC scores 5 of 20 or less at home.

`python experiments/abc-other-tasks/score.py` works out the table from [results/](results), which has one line for each trial.

## How far to trust the judge

ABC's judge ends a trial at the first moment that looks like success. A mug can still be in the gripper then, and a plate can be just out of the gripper and not yet settled.
So we put each trial on MÖBIUS back to where it ended, took the arms away and let everything settle for 2 seconds.

| Task | Passed the judge | Still passed after the arms let go |
|---|---|---|
| Turn mugs right side up | 20 | 16 |
| Load plates into the dish rack | 23 | 17 |
| Sweep up paper scraps | 1 | 1 |

**Hanging mugs needed a stricter judge.** ABC's judge passes any mug that is within 115 mm of the rack's trunk and above its foot, so a mug that stands on the table can pass. It passed 7 of 20 trials in
ABC's scene and 15 of 40 on MÖBIUS, and none of those 15 left every mug hanging. So we ran the task again with the same 20 and 40 seeds, whatever ABC scored at home. `fill.py` would stop at 20 on MÖBIUS. `strict_judge.py` passes a trial when every mug stays on the rack for
2 seconds in a row, with no arm, table or foot of the rack touching it. `results/strict/` has those trials, and `abc_judge` in each line says whether ABC's judge would have passed it.

`letgo.py` and `hang_check.py` make these checks from the end of each trial, which `results/end-states/` holds. ABC's evaluation doesn't save the ends of the trials in its own scene.

## What changes between the two scenes

`to_mobius.py` changes a copy of ABC's simulator. ABC's objects, cameras, light, judges and evaluation stay the same.

- MÖBIUS's white table, walls, frame and two posts take the place of ABC's gate and walls.
- The arms stand 305 mm from the middle, and ABC has 310 mm.
- The middle of the turntable is 15 mm higher than the table, and objects start clear of it. Otherwise they start wherever ABC's code puts them.

ABC's simulator draws the walls dark in both scenes, because its one lamp points straight down.

## Run it yourself

You need Linux and an NVIDIA GPU with 11 GB. ABC's policy is an 8 GB download. Everything below runs from the folder that holds both repositories.

1. **Get ABC's code, policy and models.** We used commit `d0832d1`.

   ```sh
   git clone https://github.com/amazon-far/abc && cd abc && git checkout d0832d1
   uv sync --python 3.12
   uv run prepare.py --pretrained                                       # the policy, and the models for its tasks
   cd ..
   ```

2. **Make the changed copy.** It can share the policy and the models with the first one.

   ```sh
   cp -r abc abc-mobius
   python3 mobius/experiments/abc-other-tasks/to_mobius.py abc-mobius
   ```

3. **Run a task,** first in ABC's scene and then on MÖBIUS.

   ```sh
   python3 mobius/experiments/abc-other-tasks/fill.py --home abc --mobius abc-mobius --out my-results \
       abc:turn_mug_right_side_up mobius:turn_mug_right_side_up
   ```

4. **Use the stricter judge** for the mug rack. Run this on a second pair of copies, and pass those two folders to `fill.py`.

   ```sh
   python3 mobius/experiments/abc-other-tasks/strict_judge.py abc-strict
   python3 mobius/experiments/abc-other-tasks/strict_judge.py abc-mobius-strict
   ```

5. **Check our passes.** This uses the trials in `results/`.

   ```sh
   cd abc-mobius
   MUJOCO_GL=egl ../abc/.venv/bin/python ../mobius/experiments/abc-other-tasks/letgo.py turn_mug_right_side_up
   MUJOCO_GL=egl ../abc/.venv/bin/python ../mobius/experiments/abc-other-tasks/hang_check.py
   ```

## What each result says

| Field | Meaning |
|---|---|
| `seed` | The seed that we asked for |
| `success` | ABC's judge passed the trial |
| `reward` | The share of the objects that were done at the end, by ABC's judge |
| `steps` | Simulated steps. A trial stops at 3,540. |
| `resampled` | ABC's code couldn't place the objects for this seed, so it used the seed plus 100,000. It happened once, for seed 2062 of the dish rack. |

## Whose work this uses

| What | From | Licence |
|---|---|---|
| The policy | [ABC](https://github.com/amazon-far/abc) | Apache 2.0, with the DINOv3 licence on its vision part. It isn't in this repository. |
| The simulator, the scenes and the judges | ABC | Apache 2.0. `to_mobius.py` changes your own copy. |
| The mugs, plates, racks and tools | ABC's packs of models | They aren't in this repository. |
