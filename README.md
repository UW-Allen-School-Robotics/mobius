# MÖBIUS

![Two robot arms work at MÖBIUS. One lifts a part off a belt, and the other lowers a part into the turntable.](site/img/hero.webp)

MÖBIUS is an open robot benchmark that resets, scores and changes its own tasks, for hundreds of trials in a row. Bring your
robot, and run our tasks or yours.

- **Native tasks reset themselves.** Four conveyors return every part to your robot, so a run goes on overnight.
- **Scores every trial.** A light beam, an NFC tag and a camera check the result.
- **Compares across labs.** Each test has a code, so two labs can run exactly the same one.
- **Novel tasks with adaptable difficulty.** The belts, the turntable and motorized plates change the task during a run.
- **Runs tabletop experiments, policies and benchmarks.** [Report cards](docs/report-cards.md) say how much MÖBIUS would help with published benchmarks.
- **Works with any robot.** Bring an arm, a mobile robot or a humanoid, and your own policy.
- **Grows with your tasks.** The hardware is open. Print a plate, or design your own.

MÖBIUS stands for Manipulation Open Benchmark for Infinite, Unattended Sorting.

## What you can use today

| Part | What it gives you |
|---|---|
| Catalog | Nineteen plates, nine inserts and twelve objects to download and print. |
| Simulation | Three tasks run in MuJoCo with one arm. |
| Experiment file and scoring | Describe a test, share its code and score a run from its log. |
| API | Version 0.1 of the design. Read it, and tell us what your code needs. |
| Build guide | The main parts, and every cable drawn wire by wire. |

Next come the first build, the controller's software and the assembly steps. You can help with any of them, so [start here](CONTRIBUTING.md).

## See the site

The site is at https://uw-allen-school-robotics.github.io/mobius/. You can also run it on your computer with Python 3.11 or newer.

```sh
python3 build.py
python3 -m http.server 8772 --directory site
```

Then open http://localhost:8772.

## Try the simulation

[docs/sim-env.md](docs/sim-env.md) shows how to run a policy on a task. [docs/sim-assets.md](docs/sim-assets.md) shows how to load the plates and the objects
on their own. [docs/sim-mini.md](docs/sim-mini.md) has a whole scene: MÖBIUS Mini with moving belts and two Franka arms.

## What is here

| Path | What it holds |
|---|---|
| `catalog/tasks/` | One folder for each task, with one `entry.toml` |
| `catalog/plates/` | One folder for each task plate, with its CAD, its entry and its fit check |
| `catalog/inserts/` | One folder for each insert that drops into the optional tabletop |
| `catalog/tools/` | One folder for each tool that the robot uses and puts back |
| `catalog/objects/` | One folder for each object that the robot handles, with STEP and STL files |
| `catalog/published/` | One report card for each outside policy or dataset that we graded. [docs/report-cards.md](docs/report-cards.md) has the format. |
| `catalog/tests/` | The tests on the scoreboard, with one file for each |
| `experiments/` | Setups, each described by one `experiment.toml` |
| `results/` | Recorded runs. It is empty until the first run. |
| `docs/experiment-format.md` | How one file describes a whole experiment |
| `tools/experiment.py` | It checks an experiment file, records the exact designs and draws the setup. |
| `tools/score.py` | It works out a run's score from its log. |
| `pages/` | The site's pages. `build.py` puts each one in the shared frame and writes it to `site/`. |
| `levers.toml` | The levers that make a task easier or harder |
| `parts.toml` | The main parts for one MÖBIUS |
| `docs/maze.md` | How to make a maze of any complexity |
| `docs/api.md` | A draft of the API: runs, live events, cameras and results |
| `site/` | The site. It is plain HTML, CSS and JavaScript. |
| `build.py` | It checks the catalog and writes `site/catalog.js`. |
| `tools/check_plate.py` | It checks that a plate fits the turntable. |
| `docs/` | The standards for plates, inserts and wings, and drafts of the leaderboard and the turntable API |

## Add a plate

[CONTRIBUTING.md](CONTRIBUTING.md) has the steps, from a blank to a pull request.

## Add a task

1. Copy a similar folder in `catalog/tasks/` and rename it after your task.
2. Fill in its name, summary, skill and lever settings. `arms` is the fewest arms that can do the task. Use the setting names from `levers.toml`.
3. Give it a `family` from `catalog/families.toml`, so the site can group it. If it belongs with other tasks, add `chain = { id = "...", step = n }` with a chain from
   `catalog/chains.toml`. A ladder runs from easy to hard, and a sequence is one job split into tasks.
4. Name the closest task in another benchmark, if there is one. Say what differs.
5. Set its status. Every status above `sketch` needs a proof.
6. Run `build.py`, then open a pull request.

| Status | What it means | Proof |
|---|---|---|
| `sketch` | Someone drew it and worked out its sizes. | None needed |
| `cad` | Someone modelled it and fitted it to the turntable. | A picture or a CAD file |
| `simulated` | A robot did it in simulation. | A `[simulated]` record in the entry |
| `built` | Someone made it and fitted it. | A photo |
| `tested` | A real robot ran it. | A video or a run log |

## Licence

| What | Licence |
|---|---|
| Code | Apache 2.0, in [LICENSE-CODE](LICENSE-CODE) |
| The YAM arm's model | MIT, © I2RT Robotics, from [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie). Its [licence](src/mobius_sim/menagerie/i2rt_yam/LICENSE) is beside it. |
| CAD files, catalog, documents and pictures | CC BY 4.0, in [LICENSE-DESIGN](LICENSE-DESIGN). An entry that builds on someone else's design can carry its own licence, and its card shows it. The SwapBot dock is CC BY-NC-SA 4.0, like SwapBot itself. |

[AUTHORS](AUTHORS) lists the MÖBIUS Authors, and [CITATION.cff](CITATION.cff) says how to cite the project. We develop MÖBIUS at the University of
Washington's Paul G. Allen School of Computer Science & Engineering.
