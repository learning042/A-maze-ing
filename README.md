*This project has been created as part of the 42 curriculum by tpinto-v, jlandeir.*

# A-Maze-ing

## Table of contents

- [Description](#description)
- [Project structure](#project-structure)
- [Instructions](#instructions)
  - [Requirements](#requirements)
  - [Installation](#installation)
  - [Makefile rules](#makefile-rules)
  - [Running](#running)
  - [Tests](#tests)
- [Configuration file](#configuration-file)
- [Output file format](#output-file-format)
- [Visual representation](#visual-representation)
- [Maze generation algorithms](#maze-generation-algorithms)
  - [DFS (depth-first search)](#dfs-depth-first-search)
  - [Kruskal](#kruskal)
  - [Aldous-Broder](#aldous-broder)
  - [Non-perfect mazes](#non-perfect-mazes)
  - [Why these algorithms](#why-these-algorithms)
- [Reusable module](#reusable-module)
  - [Why a wheel (`.whl`)?](#why-a-wheel-whl)
  - [Build and install](#build-and-install)
  - [Basic example](#basic-example)
  - [Accessing the maze and a solution](#accessing-the-maze-and-a-solution)
- [Team and project management](#team-and-project-management)
  - [Roles](#roles)
  - [Planning and how it evolved](#planning-and-how-it-evolved)
  - [What worked well and what could be improved](#what-worked-well-and-what-could-be-improved)
  - [Tools](#tools)
- [Resources](#resources)
  - [Use of AI](#use-of-ai)
- [License](#license)


## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, generates a maze (perfect or not), writes its hexadecimal wall
representation to a file, solves it with a shortest-path search and displays
it in the terminal with an interactive menu.

- **Perfect maze** (`PERFECT=True`): exactly one path between the entry and the
  exit, no loops.
- **Non-perfect maze** (`PERFECT=False`): a board usable by a Pac-Man-like game.
  Every cell is reachable, there are loops (several independent routes) and
  dead-ends are removed whenever possible.
- In both modes the maze has walls on its external borders, coherent walls
  between neighbouring cells, no open area bigger than 2x2, and a "42" pattern
  made of fully closed cells (omitted, with an error message, if the maze is
  too small).

Features beyond the mandatory part: three generation algorithms (DFS, Kruskal,
Aldous-Broder), animation of the generation and of the solver, and colour
customisation.

The generation logic lives in a standalone, pip-installable package called
**`mazegen`** (see [Reusable module](#reusable-module)). The program in this
repository (`a_maze_ing.py`) is one user of that package.

[↑ Back to table of contents](#table-of-contents)

## Project structure

```
.
├── a_maze_ing.py                     main program: menu and display
├── parsing.py                        config file parsing (pydantic)
├── config.txt                        default configuration
├── Makefile
├── pyproject.toml                    the application (depends on mazegen)
├── requirements.txt                  dependencies for pip users
├── mazegen-1.0.0-py3-none-any.whl    built reusable wheel package
├── mazegen-1.0.0.tar.gz              built reusable tar.gz package
├── LICENSE.md
├── README.md
└── mazegen/                          source of the reusable package
    ├── pyproject.toml
    ├── README.md                     documentation of the package
    └── src/mazegen/                  cell, maze, maze_gen, disjoint_set,
                                      solve_maze, render, constants, tuple_op
```

[↑ Back to table of contents](#table-of-contents)

## Instructions

### Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) (default) or `pip` with a virtual environment

### Installation

With uv (default), the dependencies, including the `mazegen` package from the
`.whl` at the root of the repository, are installed in `.venv`:

```
make install
```

With pip (export `PKG_MANAGER=pip` once for the current shell session, or pass
`PKG_MANAGER=pip` to individual `make` calls):

```
export PKG_MANAGER=pip
make venv             # creates ./venv
make install          # pip install -r requirements.txt
make run              # runs using ./venv
```

### Makefile rules

| Rule | What it does |
|---|---|
| `make install` | Install the dependencies (`uv sync`, or `pip install -r requirements.txt` with `PKG_MANAGER=pip`). |
| `make run` | Run `python3 a_maze_ing.py config.txt`. |
| `make debug` | Run the program with `pdb`. |
| `make clean` | Remove every `__pycache__`, `.mypy_cache` and `.pytest_cache` directory (the virtual environments are skipped). |
| `make lint` | Run `flake8` and `mypy` with `--warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs`. |
| `make lint-strict` | Run `flake8` and `mypy --strict`. |
| `make venv` | Create the virtual environment `venv/` with the `venv` module (only with `PKG_MANAGER=pip`). |

Variables you can override (via `export VAR=value` or `make <rule> VAR=value`):

```
make run CONFIG_FILE=my_config.txt          # another config file (default: config.txt)
make install PKG_MANAGER=pip                # use pip instead of uv (creates the venv if missing)
make venv PKG_MANAGER=pip VENV_NAME=my_env  # venv name (default: venv with pip, .venv with uv)
make venv PKG_MANAGER=pip PYTHON=python3.11 # interpreter that creates the venv (default: python3)
```

### Running

```
python3 a_maze_ing.py config.txt
```

`config.txt` is the only argument. Every error (missing file, invalid syntax,
invalid values, impossible maze parameters) prints a clear message on `stderr`
and exits with status 1.

### Tests

The test suite (`test_a_maze_ing.py`) checks the generators through the output
file, with the rules of the subject:

```
uv run pytest -q            # or: python -m pytest -q
```

[↑ Back to table of contents](#table-of-contents)

## Configuration file

One `KEY=VALUE` pair per line. Lines starting with `#` and empty lines are
ignored. A key cannot appear twice, and unknown keys are rejected. Parsing and
validation are done in `parsing.py` with [pydantic](https://docs.pydantic.dev/).

Example (this is the default `config.txt`):

```
# Maze size
WIDTH=15
HEIGHT=10

# Entry and exit
ENTRY=14,9
EXIT=0,0

# Output
OUTPUT_FILE=maze.txt

# Perfect maze
PERFECT=True

# Optional seed
# SEED=42

# Optional algorithm - Must be one of "DFS", "KRUSKAL" or "ALDOUS_BRODER"
# ALGORITHM=KRUSKAL

# Optional frame duration
# FRAME_DURATION=0.1

# Optional 42 pattern
# HAS_42=False
```

| Key | Required | Description |
|---|---|---|
| `WIDTH` | yes | Number of columns. Positive integer. |
| `HEIGHT` | yes | Number of rows. Positive integer. |
| `ENTRY` | yes | Entry coordinates `x,y`. Must be inside the maze and not in the 42 pattern. |
| `EXIT` | yes | Exit coordinates `x,y`. Must be inside the maze, different from `ENTRY` and not in the 42 pattern. |
| `OUTPUT_FILE` | yes | Path of the output file. |
| `PERFECT` | yes | `True` or `False` (case-sensitive: no other value is accepted). |
| `SEED` | no | Integer seed for reproducible mazes. If omitted, a random seed is used. |
| `ALGORITHM` | no | `DFS` (default), `KRUSKAL` or `ALDOUS_BRODER`. |
| `FRAME_DURATION` | no | Seconds between animation frames. Positive float, default `0.01`. |
| `HAS_42` | no | `True` (default) or `False`. Forced to `False` when `WIDTH < 9` or `HEIGHT < 6`; an error message is then printed. |

[↑ Back to table of contents](#table-of-contents)

## Output file format

One hexadecimal digit per cell, one row per line. Each bit is `1` when the wall
is closed:

| Bit | Direction |
|---|---|
| 0 (LSB) | North |
| 1 | East |
| 2 | South |
| 3 | West |

For example `3` (`0011`) means the north and east walls are closed, and `A`
(`1010`) means the east and west walls are closed. After the grid come an empty
line and three lines: the entry coordinates, the exit coordinates (both as
`x,y`) and the shortest path from the entry to the exit using `N`, `E`, `S`,
`W`. Every line ends with `\n`.

The output can be checked with the `maze_analyzer.py` script provided with the
subject.

[↑ Back to table of contents](#table-of-contents)

## Visual representation

The maze is drawn in the terminal with ANSI 24-bit colours (walls, floor, entry,
exit, 42 pattern and shortest path). The generation and the solving are
animated. After the maze is shown, a menu offers:

1. Re-generate a new maze
2. Show / Hide the shortest path
3. Change the maze colours (wall and floor)
4. Quit

[↑ Back to table of contents](#table-of-contents)

## Maze generation algorithms

All the algorithms start from the entry cell, never open a wall towards a cell
of the 42 pattern, and all of them produce a perfect maze (a spanning tree of
the grid). They share the generator interface `MazeGenerator`
(`mazegen/src/mazegen/maze_gen.py`): each one implements `generator()`, which
yields the maze every time it changes, which is what makes the animation
possible.

### DFS (depth-first search)

Starting from the entry, it moves to a random unvisited neighbour, opening the
wall between them, and keeps going as deep as possible. When the current cell
has no unvisited neighbour it backtracks. It ends when the stack is empty. It is
iterative (explicit stack), so big mazes do not hit Python's recursion limit.
The result tends to have long winding corridors. Every cell is visited exactly
once and is joined to the maze by a single wall, so there are no loops.

### Kruskal

Every cell starts in its own set (`DisjointSet` in `disjoint_set.py`). All the
walls between adjacent cells are shuffled, and a wall is opened only if the two
cells are in different sets, in which case the sets are merged. Since a wall
never joins two cells that are already connected, no loop can appear, and in
the end every cell is connected.

To find the representative of a set, `find()` walks up the parents until it
reaches the root. As a small optimisation (path compression), it then walks the
same path again and points every cell on it straight at the root, so the next
`find()` on those cells takes a single step.

### Aldous-Broder

A random walk: from the entry, move to a random neighbour. If it was not
visited yet, open the wall to it and mark it as visited; otherwise just move
there. It stops when every cell has been visited. Walls are only opened towards
unvisited cells, so no loop is created. Its advantage is that every possible
maze has the same probability of being generated, but it is slower than the
other two. To keep the animation fast, the generator only yields when a wall
is actually opened.

### Non-perfect mazes

When `PERFECT=False` the perfect maze is post-processed by `Maze.pacman()`:
every dead-end (outside the 42 pattern) gets one of its walls opened, which
creates loops. Opening walls can create wide open areas, so
`fill_horizontal_holes()` and `fill_vertical_holes()` close walls again to
avoid open areas bigger than 2x2.

### Why these algorithms

DFS is simple and standard. Aldous-Broder is easy to write and, unlike DFS,
does not favour any kind of maze (uniform spanning trees). Kruskal is
interesting because of the disjoint-set structure.

[↑ Back to table of contents](#table-of-contents)

## Reusable module

The maze generation is a standalone package called **`mazegen`**, with no
dependencies, whose source is in `mazegen/`. It contains the generators
(`DFSGenerator`, `KruskalGenerator`, `AldousBroderGenerator`, all subclasses of
`MazeGenerator`), the `Maze` and `Cell` classes, the BFS solver and the terminal
renderer. The config parser (`parsing.py`) and the menu (`a_maze_ing.py`) are
specific to this project and are not part of it.

The full documentation is in [`mazegen/README.md`](mazegen/README.md) and is
also embedded in the package. A short version follows.

### Why a wheel (`.whl`)?

A wheel (`mazegen-1.0.0-py3-none-any.whl`) is a pre-built distribution format
(PEP 427). Using a `.whl` instead of building from source every time:

- Avoids invoking the build backend (`uv` / `setuptools` / `build`) on target
  machines or CI/deployment steps where build tools may not be needed.
- Makes installation faster and more predictable, including in offline or
  air-gapped environments (copying a single `.whl` file).
- Keeps a concrete artifact ready to install directly with `pip` or `uv`.

### Build and install

The pre-built wheel is `mazegen-1.0.0-py3-none-any.whl` at the root of the
repository.

#### Installing the package

From the built wheel:

```
pip install ./mazegen-1.0.0-py3-none-any.whl
```

Or directly from the `mazegen/` source directory:

```
pip install ./mazegen
# or in editable mode during development:
pip install -e ./mazegen
```

#### Building the wheel

You can build from the repository root or from inside `mazegen/` by passing
the target path:

```
# From the repository root with uv
uv build mazegen --wheel --out-dir .

# From outside or inside mazegen/ with pip wheel or python -m build
pip wheel --no-deps ./mazegen -w dist/
python -m build --wheel ./mazegen --outdir dist/
```

Passing a local path (such as `.` or `./mazegen` or `/path/to/mazegen`) builds
from local source files; passing a package name (e.g. `mazegen`) looks up that
package in the configured index (such as PyPI) rather than local source edits.

### Basic example

```python
from mazegen import DFSGenerator          # or KruskalGenerator, AldousBroderGenerator
from mazegen.solve_maze import solve_maze, get_path

maze = DFSGenerator().creator(
    width=20,                              # custom size
    height=15,
    start=(0, 0),                          # (row, col)
    end=(14, 19),                          # (row, col)
    is_perfect=True,                       # False: Pac-Man-like board
    seed=42,                               # custom seed: reproducible maze
)
if maze is None:                           # generation interrupted with Ctrl+C
    raise SystemExit(1)
```

`creator()` also prints the generation animation in the terminal; lower
`frame_duration` (default `0.001` seconds) to speed it up. `start` and `end`
are `(row, col)` here, while the config file and the output file use `x,y`.

### Accessing the maze and a solution

```python
cell = maze.get_cell(0, 0)                 # row, column
print(cell.north, cell.east, cell.south, cell.west)   # True = wall closed
print(cell.hex())                          # hex digit of the output file

for _ in solve_maze(maze):                 # BFS, yields at each step
    pass
print(get_path(maze))                      # shortest path, e.g. "SSEENE..."

maze.show("hex", "maze.txt")               # writes the output file format
```

The grid itself is `maze.grid[row][col]`, a list of lists of `Cell`.

[↑ Back to table of contents](#table-of-contents)

## Team and project management

### Roles

- **jlandeir**: DFS, Kruskal and Aldous-Broder generators, first versions of the
  `Cell` and `Maze` classes, the `DisjointSet` class, fixes in the Makefile and
  the standalone module.
- **tpinto-v**: configuration parsing, BFS solver, help on DFS, changes on
  Kruskal (and its disjoint set) and Aldous-Broder, first versions of the
  colouring functions, Makefile and this README.

Both worked on the `Cell` and `Maze` classes and on the rendering.

### Planning and how it evolved

We expected the classes (`Cell`, `Maze`, generators, solver) to be
straightforward, and they mostly were. What changed along the way:

- The maze was first printed as plain characters without colours; we moved to a
  character map rendered with RGB colours (`render.py`).
- The config started as a dictionary, which made the type hints noisy, so we
  replaced it with a pydantic model.
- Aldous-Broder was too slow at first because it yielded at every step of the
  walk instead of only when a wall changed.
- The "no open area bigger than 2x2" rule only came back to us when we tested
  non-perfect mazes, which is why `fill_horizontal_holes()` and
  `fill_vertical_holes()` were added late.
- The generation code started next to the program and was later moved into the
  `mazegen` package, so it could be built as a wheel and reused.

### What worked well and what could be improved

- Worked well: pydantic for the config, generators that yield (animation for
  free), and sharing the same `Maze` and `Cell` classes between generators and
  solver.
- To improve: think about the open-area rule from the start, add automated tests
  (pytest) for the generators and the parser earlier, and make the package
  quieter (no terminal animation unless asked).

### Tools

Git and GitHub, uv, pydantic, mypy, flake8, pytest and `pdb` (through the
Makefile).

[↑ Back to table of contents](#table-of-contents)

## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Depth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Depth-first_search)
- [Kruskal's algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Kruskal%27s_algorithm)
- [Disjoint-set data structure (Wikipedia)](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
- [ANSI escape code (Wikipedia)](https://en.wikipedia.org/wiki/ANSI_escape_code)
- [PEP 257 - Docstring conventions](https://peps.python.org/pep-0257/)
- [pydantic documentation](https://docs.pydantic.dev/)
- [uv documentation](https://docs.astral.sh/uv/)

### Use of AI

<!-- TODO: confirm and adapt, jlandeir must add his own use. -->
LLM (Claude) was used to review the code and find bugs, to explain the PEP 257
docstring conventions, to write a test suite and to help writing both this README and the one in the package. The design of the project, the algorithms and the code were written by us.

[↑ Back to table of contents](#table-of-contents)

## License

See `LICENSE.md` at the root of this repository.

[↑ Back to table of contents](#table-of-contents)

