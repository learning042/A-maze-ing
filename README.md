*This project has been created as part of the 42 curriculum by learning042.*

# A-Maze-ing

A terminal maze generator and solver. It reads a small config file, builds a
maze with one of three algorithms (animated in the terminal), writes it to a
file in a compact hexadecimal format together with the shortest path from entry
to exit, and then lets you play with the result in an interactive menu.

The generation logic lives in a standalone, reusable package called
[`mazegen`](mazegen/README.md); `a_maze_ing.py` and `parsing.py` are just the
command-line front-end built on top of it.

## Description

- **Algorithms:** DFS (recursive backtracker), Kruskal and Aldous-Broder.
- **Perfect or imperfect mazes:** a perfect maze has exactly one path between
  any two cells. An imperfect one has loops and several possible routes.
- **"42" icon:** when the maze is at least 9x6, a 42 pattern made of fully
  closed cells is drawn in the middle.
- **Solver:** breadth-first search, so the path written to the output file is
  always the shortest one. The search is animated too.
- **Reproducible:** pass a `SEED` and you get the same maze every time.
- **Interactive menu:** regenerate, show/hide the shortest path and change
  wall/floor colours without restarting the program.

## Instructions

### Requirements

- Python 3.10
- [uv](https://docs.astral.sh/uv/) (default) **or** pip
- A terminal with true-colour (24-bit) ANSI support and UTF-8

### Install

With uv (default):

```bash
make install
```

With pip:

```bash
make venv PKG_MANAGER=pip
make install PKG_MANAGER=pip
```

`make install PKG_MANAGER=pip` runs `pip install -r requirements.txt` inside
the `venv/` folder. The `mazegen` package is installed from the wheel in
`mazegen/dist/`.

### Run

```bash
make run                       # uses config.txt
make run CONFIG_FILE=my.txt    # uses another config
make run PKG_MANAGER=pip       # same thing, using the pip venv
```

or directly:

```bash
python a_maze_ing.py config.txt
```

### Other Makefile targets

| Target             | What it does                                           |
|--------------------|--------------------------------------------------------|
| `make debug`       | Runs the program under `pdb`                           |
| `make lint`        | `flake8` + `mypy` with the standard flags              |
| `make lint-strict` | `flake8` + `mypy --strict`                             |
| `make clean`       | Removes `__pycache__` and `.mypy_cache` folders        |
| `make venv`        | Creates the virtualenv (pip mode only)                 |

### Interactive menu

After the maze is generated and solved you get:

```
1. Re-generate a new maze
2. Show / Hide the shortest path
3. Change the maze colours
4. Quit
```

`Ctrl+C` / `Ctrl+D` at the menu quits. `Ctrl+C` during an animation cancels it.

## Configuration file

One `KEY=VALUE` pair per line. Blank lines and lines starting with `#` are
ignored. Spaces around `=` are allowed. Unknown keys, duplicated keys and
malformed lines are rejected with an error message.

| Key              | Required | Type / format          | Default | Description |
|------------------|:--------:|------------------------|---------|-------------|
| `WIDTH`          | yes      | positive integer       | -       | Number of columns |
| `HEIGHT`         | yes      | positive integer       | -       | Number of rows |
| `ENTRY`          | yes      | `x,y`                  | -       | Entry cell. `x` is the column, `y` the row, `0,0` is the top-left cell |
| `EXIT`           | yes      | `x,y`                  | -       | Exit cell, same convention. Must differ from `ENTRY` |
| `OUTPUT_FILE`    | yes      | path                   | -       | File where the maze is written |
| `PERFECT`        | yes      | boolean                | -       | `True` for a perfect maze (one path only). Accepts `True/False`.|
| `SEED`           | no       | integer                | random  | Seed for reproducible mazes |
| `ALGORITHM`      | no       | `DFS`, `KRUSKAL`, `ALDOUS_BRODER` | `DFS` | Generation algorithm |
| `FRAME_DURATION` | no       | positive float (s)     | `0.01`  | Delay between animation frames |
| `HAS_42`         | no       | boolean                | `True`  | Draw the 42 icon (ignored if the maze is smaller than 9x6) |

Rules checked at startup:

- `ENTRY` and `EXIT` must be inside the maze and different from each other.
- `ENTRY` and `EXIT` cannot be on a cell of the 42 icon.
- All required keys must be present.

Example (`config.txt`):

```ini
# Maze size
WIDTH=15
HEIGHT=10

# Entry and exit (x,y)
ENTRY=14,9
EXIT=0,0

# Output
OUTPUT_FILE=maze.txt

# Perfect maze
PERFECT=True

# Optional
# SEED=42
# ALGORITHM=KRUSKAL
# FRAME_DURATION=0.1
```

## Output file format

```
bd5539555157
c3f96afff853
...
c7c5546c6c6e

0,0
11,7
SESSSWSEENESSEESENESENESENNESS
```

1. **One line per row, one hex digit per cell.** Each digit encodes the closed
   walls of the cell: `north = 1`, `east = 2`, `south = 4`, `west = 8`, added
   together. `F` is a cell with four walls, `0` is a cell with none.
2. An empty line.
3. Entry coordinates as `x,y`.
4. Exit coordinates as `x,y`.
5. The shortest path from entry to exit, as a string of `N`, `E`, `S`, `W`.

## Algorithms

| Algorithm | How it works | Result |
|-----------|--------------|--------|
| **DFS** (default) | Starts at the entry, repeatedly moves to a random unvisited neighbour, knocking the wall down. When stuck, backtracks using a stack. | Long, winding corridors with few branches. Fast. |
| **Kruskal** | Shuffles every wall between neighbouring cells. A wall is removed only if the two cells are not yet connected, which is tracked with a disjoint-set (union-find) structure. | Many short dead ends, uniform look. |
| **Aldous-Broder** | Random walk over the grid. Whenever the walk reaches a cell that was never visited, the wall it came through is removed. | Unbiased (every perfect maze is equally likely), but slow because the walk revisits cells a lot. |

All three produce a perfect maze. When `PERFECT=False`, a post-processing step
(`Maze.pacman`) opens a wall next to every dead end, creating loops, and then
closes walls again where that created wide open areas.

**Why DFS is the default:** it is the fastest of the three, it always finishes in
a number of steps proportional to the number of cells, and the long corridors
make the animation and the shortest-path solution look good.

**Solver:** breadth-first search from the entry. Because every move has the same
cost, the first time BFS reaches the exit it has found a shortest path.

## Reusable code

Everything in the [`mazegen`](mazegen/README.md) package is independent of the
command-line interface and can be installed on its own:

- `MazeGenerator` (abstract) and `DFSGenerator`, `KruskalGenerator`,
  `AldousBroderGenerator` - add your own algorithm by subclassing.
- `Maze` and `Cell` - the data structure, with wall editing, neighbour lookup,
  hex export and the solver.
- `DisjointSet` - generic union-find with path compression.
- `render_maze` / `colorize_string` - ANSI true-colour rendering.

See [`mazegen/README.md`](mazegen/README.md) for usage and build instructions.

## Project structure

```
.
├── a_maze_ing.py        # entry point and interactive menu
├── parsing.py           # config file parsing and validation (pydantic)
├── config.txt           # example configuration
├── Makefile
├── pyproject.toml       # uv project
├── requirements.txt     # same dependencies, for pip users
└── mazegen/             # standalone, reusable package
    ├── pyproject.toml
    ├── README.md
    ├── dist/            # built wheel / sdist
    └── src/mazegen/
        ├── __init__.py
        ├── cell.py
        ├── constants.py
        ├── disjoint_set.py
        ├── maze.py
        ├── maze_gen.py
        ├── render.py
        ├── solve_maze.py
        └── tuple_op.py
```

## Team and project management

<!-- TODO: fill this in with what actually happened. -->

- **Roles:** _who did what_
- **Planning:** _how you planned it and how the plan changed along the way_
- **What worked well / what could be improved:** _..._
- **Tools used:** `uv`, `flake8`, `mypy`, `pytest`, `pdb`, _..._

## Resources

- Jamis Buck, *Mazes for Programmers* (Pragmatic Bookshelf) and his
  "Maze Generation" blog series.
- [Maze generation algorithm - Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Disjoint-set data structure - Wikipedia](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
- [ANSI escape code - Wikipedia](https://en.wikipedia.org/wiki/ANSI_escape_code)
  (cursor movement and 24-bit colours used by the renderer)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [uv documentation](https://docs.astral.sh/uv/)

### Use of AI

<!-- TODO: be specific and honest. Example below, edit it. -->

AI was used for: _e.g. reviewing code, drafting documentation (this README and
the docstrings), explaining algorithms_. Everything generated was read, tested
and adjusted by the authors, who understand and can explain all of it.
