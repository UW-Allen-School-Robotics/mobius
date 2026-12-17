# MÖBIUS simulation models

Load MÖBIUS's objects and task plates in MuJoCo. Each model comes from the same CAD file that you print, so your simulation and your hardware share
one geometry.

The models use the Personal Robotics Lab's [asset_manager](https://github.com/personalrobotics/asset_manager) format. Each one is a folder with a MuJoCo
file and a `meta.yaml`.

```sh
pip install "mobius_assets[sim] @ git+https://github.com/UW-Allen-School-Robotics/mobius"
```

Leave out `[sim]` if you only want the files. Add `@` and a commit to the end of the address to stay on one version.

```python
import mujoco
from asset_manager import AssetManager
from mobius_assets import CATALOG_DIR

assets = AssetManager(CATALOG_DIR)
assets.by_category("peg")                        # ['hexagon-peg', 'rectangle-peg', 'round-peg']
plate = mujoco.MjModel.from_xml_path(assets.get_path("fmb-quadrant", "mujoco"))
assets.get("fmb-quadrant")["mobius"]["holes"]    # where each hole is, and which object it accepts
```

| Model | What it is |
|---|---|
| `round-peg`, `hexagon-peg`, `rectangle-peg` | Three pegs with the sections of FMB's small set, 60 mm long |
| `fmb-quadrant` | The plate with their three holes, 50 mm deep, with 1.5 mm of clearance on each side. The hexagon hole has 1.0 mm. |
| `maze-quadrant` | The plate with a 3 mm steel pin in each of its three holes |
| `maze-stairs-2`, `maze-forks-3` | Two parts with a maze cut into them. Their `meta.yaml` has the level, the seed and the route. |
| `shapes-quadrant` | The easier plate. The hexagon hole is 10 mm deep, and sleeves make the rectangle and round holes 24 mm deep. The clearances are the same as on `fmb-quadrant`. |

## Before you use them

- **Use a timestep of 2 ms or less.** The contacts are stiffer than MuJoCo's default, because the clearances are small.
- **Mass and friction are estimates.** The mass is for solid PETG, so a print with infill is lighter. The friction is a placeholder.
- **The hexagon peg also falls through the round hole.** It is 33.9 mm across its corners, and the round hole is 35.4 mm wide. Score a trial by the
  hole as well as the object.

## The fit check

`tools/fit_check.py` drops each peg at each hole of the two peg plates at 72 angles. Both plates gave the same table, and `docs/sim-fit-check.json` has every result.
Every peg starts upright, so the check doesn't cover a tilted peg.

| | Round hole | Hexagon hole | Rectangle hole |
|---|---|---|---|
| Round peg | Passes | Stops. It is 0.5 mm too big on each side. | Stops |
| Hexagon peg | **Passes**, with 0.7 mm on each side | Passes | Stops |
| Rectangle peg | Stops | Stops | Passes |

The check also drops each peg at its own hole 40 times, up to 1 mm and 2° off. The round and rectangle pegs fell in every time. The hexagon peg fell
in 31 times, because its hole is the tightest.

## Add a model

1. Add the object or plate to the catalog first. [CONTRIBUTING.md](../CONTRIBUTING.md) has the steps.
2. Add its folder name to `SIM` in `tools/build_sim.py`, with its category, its labels and its holes.
3. Build it, then run the tests.

   ```sh
   uv run --python 3.12 --group cad --group dev python tools/build_sim.py <folder>
   uv run --python 3.12 --group dev pytest tests/test_sim_assets.py
   ```

[sim-env.md](sim-env.md) explains how to run a policy on these models.

The script handles straight pegs, maze parts from `tools/maze_part.py`, and plates with upright walls. Threads and moving parts need more work.
