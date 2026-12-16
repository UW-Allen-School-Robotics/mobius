# ABC's policy on MÖBIUS's flat top

[ABC](https://abc.bot) released a policy for two YAM arms. We ran it on a simulated MÖBIUS with its flat top on, and we didn't train it on MÖBIUS at all.
**It put every bottle in the bin in 36 of 40 trials.**

| Where | Trials that worked | 95% range |
|---|---|---|
| MÖBIUS's flat top, 2 or 3 bottles | 36 of 40 | 77 to 96% |
| ABC's own simulator, 2 to 6 bottles | 18 of 20 | 70 to 97% |

Every seed counts. In one of the four misses, our own script didn't finish laying out the bottles, so the policy never started. [trials.jsonl](trials.jsonl) has
one line for each trial, and `score.py` works out the first row. We ran the second row with ABC's own evaluation tool at its default settings.

**This is a simulation,** and the flat top's measurements come from its design. Each trial starts with the bottles on a belt, which is how the scene lays them out. They are up to
169 mm long, too long for the belts' corners, so on the real machine the robot will put them back with a script.

## The scene

`mobius_sim.yam_cell.BottlesScene` is the scene. You can look at it without ABC's files:

```python
from mobius_sim.yam_cell import FIXED_BIN, BottlesScene

scene = BottlesScene(bin_at=FIXED_BIN)                    # plain shapes, with the bin where an insert over the belt would hold it
scene.reset(seed=1)
scene.setup()                                             # the scripted arm brings the bottles up through the hatch and lays them out
picture = scene.picture("top", (480, 640))                # also "left/wrist_cam", "right/wrist_cam" and "view"
```

| | |
|---|---|
| Actions and `state()` | 14 numbers in ABC's layout: six joints and a gripper for the left arm, then the same for the right. A gripper goes from 0 (closed) to 1 (open). |
| `observation(prompt)` | The state and three pictures, as ABC's simulator gives them |
| `step(action)` | One thirtieth of a second |
| `in_bin()` | How many bottles have their middle inside the bin, by the rule in ABC's own evaluation |

## Run it yourself

You need Linux and an NVIDIA GPU with 9 GB free. ABC's policy is an 8 GB download.

1. **Get ABC's code, policy and models.** We used commit `d0832d1`.

   ```sh
   git clone https://github.com/amazon-far/abc && cd abc && git checkout d0832d1
   uv sync --python 3.12
   uv run prepare.py --pretrained                                       # the policy, and the models for its tasks
   ```

2. **Start the policy,** still in ABC's folder. Wait until it prints `ready`.

   ```sh
   uv run python <mobius>/experiments/abc-bottles/abc_server.py cache/abc_dit_xl_200k_model.pt
   ```

3. **Run the trials** from MÖBIUS's folder, in a second terminal.

   ```sh
   MUJOCO_GL=egl uv run --python 3.12 --group dev python experiments/abc-bottles/run_trials.py \
       --assets <abc>/abc_sim/models/assets/task_water_bottles --out my-trials.jsonl
   python experiments/abc-bottles/score.py my-trials.jsonl
   ```

**A trial doesn't repeat exactly, even with the same seed.** When we ran three of our misses again, all three worked. So compare rates over many trials, not single seeds.

## What differs from ABC's own scene

- MÖBIUS's camera post and the raised middle of its turntable stand behind the bin, and the policy never saw them in training.
- The arms stand 305 mm from the middle, as in I2RT's station. ABC's simulator has 310 mm.
- ABC changes each bottle's size by up to 10%, and this scene doesn't.
- ABC lays its bottles all over a table 1.3 m wide. This scene keeps them within 370 mm of the middle.
- The strips that hang in the back wall's opening are drawn as solid wall.

## Whose work this uses

| What | From | Licence |
|---|---|---|
| The policy | [ABC](https://github.com/amazon-far/abc) | Apache 2.0, with the DINOv3 licence on its vision part. It isn't in this repository. |
| The light, the starting pose, the bin's places and colours, and the contact settings | ABC's simulator | Apache 2.0 |
| The bottles' models | RoboCasa's Objaverse pack, through ABC | CC BY 4.0. They aren't in this repository. |
| The bin's model | [Garbage can](https://sketchfab.com/3d-models/garbage-can-trashcan-bin-926826667ff04fb09a0907bbec54c766) by BlackCube, through ABC | CC BY 4.0. It isn't in this repository. |
| The YAM arm's model | I2RT, from MuJoCo Menagerie | MIT |
