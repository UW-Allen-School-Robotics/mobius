# Add a task plate

A task plate is the part of the turntable that your robot works on. It is either a **quadrant**, which is a quarter of the circle, or a
**deck**, which is the whole circle in one piece. A **wide plate** covers one to four quadrants of the open hub, and it passes bigger parts. Every plate follows the same standard.

## Six steps

1. **Start from a blank.** Open `site/files/blank-quadrant.step` or `site/files/blank-deck.step` in your CAD software. Both already fit
   the turntable. The wide plates have their own blanks, `site/files/blank-wide-*.step`.
2. **Design your task.** Stay inside the sizes in [docs/plate-standard.md](docs/plate-standard.md).
3. **Make your folder.** Copy `templates/plate/` to `catalog/plates/<your-plate>/`. Save your CAD there as `plate.step`, and fill in
   `entry.toml`. You can add `plate_print.stl` for people who only want to print it.
4. **Choose your objects.** Objects are the parts that the robot handles. Reuse one from `catalog/objects/` if you can, so other labs don't have to
   print a new one. To add one, copy `templates/object/` to `catalog/objects/<your-object>/`, save your CAD there as `object.step`, and run
   `tools/check_object.py` on the folder. It also writes the STL.
   You can also add a short clip of the task to `site/clips/`: an MP4, a still and its lines in `captions.json`. It helps people see what the task is.
5. **Run the fit check.** It tells you what to change if your plate does not fit.

   ```sh
   uv run --python 3.12 --with cadquery python tools/check_plate.py catalog/plates/<your-plate>
   ```

6. **Run the build, then open a pull request.**

   ```sh
   uv run --python 3.12 python build.py
   ```

## Add an insert, an object or a tool

| What | Template | Check |
|---|---|---|
| Insert, for the optional tabletop | `templates/insert/` | `tools/check_insert.py`, against [docs/insert-standard.md](docs/insert-standard.md) |
| Object, which rides the belts | `templates/object/` | `tools/check_object.py` |
| Tool, which goes back to its place | `templates/tool/` | None. Add a line drawing and say where to get it. |

Copy the template into the matching folder in `catalog/`, then run the build.

## What the fit check looks at

| Check | Why |
|---|---|
| The fixings match the blank | The pins, the hooked edge and the thumbscrew have to hold your plate. |
| The plate stays inside its space | Nothing may touch the next quadrant, the chute's cover or the hand that reaches for the thumbscrew. |
| The outer ring is flat underneath | Two rests hold the deck there when a robot pushes down. |
| A part can drop into the chute | The part has to come back by itself. A plate that only holds things is closed there instead. |
| It fits a 256 mm print bed | Most labs can then print it. |

The check writes `check.json` and a line drawing into your folder. The build refuses a plate whose file changed after its check.

## What we look at

The fit check can't judge the task. Before we merge a plate, we ask three questions:

1. Does every part come back by itself, without a person?
2. Can the light beam and the tag reader tell a success from a failure?
3. Does the task test something that the catalog doesn't have yet?

## A plate's status

| Status | What it means | Proof |
|---|---|---|
| In CAD | The plate passed the fit check | `check.json` |
| Simulated | A robot did one of its tasks in simulation | The task's `[simulated]` record |
| Built | Someone made it and fitted it | A photo |
| Tested | A robot ran the task on it | A video or a run log |

## Changing a plate

Other labs compare scores on the same plate, so its shape can't change quietly. Fix the text of an entry at any time. If the CAD changes,
add a new folder with a number at the end, such as `screw-quadrant-2`.

## Moving parts

A lid, a drawer or a knob goes in its own file beside `plate.step`, because the fit check reads the fixed plate only. Say in your summary
how the moving part gets back to its starting place.

## Sign off your commits

We use the Developer Certificate of Origin in [DCO.txt](DCO.txt). It says that you made the contribution, or have the right to share it. Add your
sign-off to every commit:

```sh
git commit -s
```

Git publishes the email address in your commits. Use GitHub's private address if you don't want to show yours. You find it under Settings, then
Emails.

## Licence

You keep the credit for your plate. By adding it, you share it under CC BY 4.0, so other labs can print it and change it. Code that you add is under
Apache 2.0. If your plate builds on a design with stricter terms, put that licence in `entry.toml` and name the work with `based_on`. [AUTHORS](AUTHORS) says how to be listed as an author.
