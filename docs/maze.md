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
