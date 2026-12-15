# Make a maze

The [maze quadrant](../catalog/plates/maze-quadrant/) has a short pin in each hole. The maze is a groove round the part, and the robot lowers, turns and
lifts the part until the pin has been all the way through. Then the part drops. So one plate takes any maze, and you only print new parts.

`tools/maze.py` makes the maze, and it needs only Python. `tools/maze_part.py` turns the same settings into a STEP and an STL.

```sh
python tools/maze.py --level forks --seed 3
python tools/maze.py --turns 5 --lifts 2 --dead-ends 6 --cols 14 --rows 6
uv run --python 3.12 --group cad python tools/maze_part.py --level forks --seed 3
```

| Level | Moves | Turns | Lifts | Dead ends |
|---|---|---|---|---|
| `slot` | 1 | 0 | 0 | 0 |
| `step` | 3 | 1 | 0 | 0 |
| `stairs` | 7 | 3 | 0 | 0 |
| `back up` | 9 | 4 | 1 | 0 |
| `forks` | 9 | 4 | 1 | 5 |
| `full maze` | 13 | 6 | 2 | As many as fit |

- **The same settings and seed always give the same maze.** Report both, and another lab can repeat your test.
- **A new seed gives a new maze with the same numbers.** Use it to test a robot on mazes that it has never seen.
- **Start with stairs and forks.** Stairs tests whether a robot can follow a path by touch. Forks tests whether it can look for one.

The path of the pin has been checked in CAD, with the part upright. In [simulation](sim-env.md#the-maze), a script that knows the way steers both catalog
parts through. Nobody has printed a part yet.

## The 3D maze

The [3D maze](../catalog/plates/maze-3d-deck/) fills the whole deck with covered lanes, ramps and bridges. The part is a [ball on a stem](../catalog/objects/maze-3d-ball/), and the
robot leads it by its handle. The slot over every lane is 8 mm wide, and the ball is 16 mm, so the ball stays in. Where a lane passes under a bridge, the bridge has an 8 mm gap for the
lower stem.

`tools/maze_3d.py` lays out a maze, and it needs only Python:

```sh
python tools/maze_3d.py --seed 21 --bridges 2 --name bridges
```

| Setting | What it sets | The catalog's maze |
|---|---|---|
| `--seed` | Which maze, among all the mazes with these settings | 21 |
| `--bridges` | How many times the way crosses over itself | 2 |
| `--short`, `--long` | The shortest and longest way, in steps of 38.5 mm | 16 and 26 |
| `--dead` | How many dead ends, as a share of the free places | 0.6 |

- **The same settings and seed always give the same maze.** The catalog's maze has 26 steps, 9 corners, 4 ramps, 2 bridges, 4 places to go wrong and 3 quarter turns of the table.
- **It plans the table's turns too.** For every step it says where the deck must stand, so that a YAM's hand can reach the ball from the robots' side.
- **The layout is a JSON file.** The CAD that turns a layout into the deck's four printed quarters isn't in this repository yet, so a new layout can't be printed from here.

The deck's checks cover shapes only. In CAD the ball rolls the whole way, can't lift out at either bridge, goes in at the start and falls out at the end. Nobody has printed it yet.
