# mazegen

A small maze generator for Python. It builds perfect or non-perfect mazes with
three algorithms (DFS, Kruskal, Aldous-Broder), solves them with a BFS, writes
them in a hexadecimal wall format and can draw them in the terminal.

It was written for the A-Maze-ing project of the 42 curriculum, by tpinto-v and
jlandeir, and is meant to be reused in other projects.

- Python 3.10 or later
- No dependencies (standard library only)

## Table of contents

- [Why a `.whl` (wheel)?](#why-a-whl-wheel)
- [Installation](#installation)
  - [Using the wheel (`.whl`)](#using-the-wheel-whl)
  - [Using directly from source](#using-directly-from-source)
- [Quick start](#quick-start)
- [Generating a maze](#generating-a-maze)
- [Accessing the maze](#accessing-the-maze)
  - [Writing the maze](#writing-the-maze)
- [Solving](#solving)
- [Drawing in the terminal](#drawing-in-the-terminal)
- [Public API](#public-api)
- [Notes](#notes)
- [Building from the sources](#building-from-the-sources)
- [License](#license)

## Why a `.whl` (wheel)?

A wheel (`.whl`) is the standard built-package format for Python (PEP 427):

- **Faster & self-contained installs:** Target environments do not need to run
  the build backend (`uv build`, `python -m build`, or `pip wheel`) every
  time they install `mazegen`.
- **Easy sharing & offline use:** A single `.whl` file can be copied, attached,
  or referenced locally without needing network access to a package index.
- **Drop-in compatibility:** Works directly with `pip install`, `uv add` /
  `uv pip install`, and `requirements.txt`.

[↑ Back to table of contents](#table-of-contents)

## Installation

You can install `mazegen` either from the **built wheel (`.whl`)** or
**directly from source**.

### Using the wheel (`.whl`)

From the built wheel at the root of the A-Maze-ing repository:

```
pip install ./mazegen-1.0.0-py3-none-any.whl
```

With `uv`:

```
uv add ./mazegen-1.0.0-py3-none-any.whl
# or into the current environment with uv pip:
uv pip install ./mazegen-1.0.0-py3-none-any.whl
```

In a `requirements.txt`:

```
./mazegen-1.0.0-py3-none-any.whl
```

### Using directly from source

From the `mazegen/` directory or passing its path from outside:

```
pip install ./mazegen
# or from inside mazegen/:
pip install .
# editable install for active development:
pip install -e ./mazegen
```

With `uv`:

```
uv add ./mazegen
# or editable:
uv add --editable ./mazegen
```

[↑ Back to table of contents](#table-of-contents)

## Quick start

```python
from mazegen import DFSGenerator
from mazegen.solve_maze import solve_maze, get_path

maze = DFSGenerator().creator(
    width=20,
    height=15,
    start=(0, 0),            # (row, col)
    end=(14, 19),            # (row, col)
    is_perfect=True,
    seed=42,
)
if maze is None:             # generation interrupted with Ctrl+C
    raise SystemExit(1)

for _ in solve_maze(maze):   # BFS, yields at each step
    pass
print(get_path(maze))        # shortest path, e.g. "SSEENE..."
```

`creator()` shows the generation animation in the terminal and clears the screen
when it ends (see [Notes](#notes)).

[↑ Back to table of contents](#table-of-contents)

## Generating a maze

Choose the algorithm by choosing the class, then call `creator()`:

| Class | Algorithm |
|---|---|
| `DFSGenerator` | Depth-first search (long winding corridors). |
| `KruskalGenerator` | Randomised Kruskal with a disjoint set. |
| `AldousBroderGenerator` | Random walk (every maze equally likely, but slower). |

All of them are subclasses of `MazeGenerator`.

```python
creator(width, height, end, start=(0, 0), wcolor=COLORS["yellow"],
        fcolor=COLORS["blue"], has_42=True, frame_duration=0.001,
        is_perfect=True, seed=None) -> Maze | None
```

| Parameter | Description |
|---|---|
| `width` | Number of columns. Must be positive. |
| `height` | Number of rows. Must be positive. |
| `end` | Exit cell as `(row, col)`. |
| `start` | Entry cell as `(row, col)`. Default `(0, 0)`. Must differ from `end`. |
| `wcolor` | Wall colour, an `(r, g, b)` tuple. See `COLORS`. |
| `fcolor` | Floor colour, an `(r, g, b)` tuple. |
| `has_42` | Draw the "42" pattern with fully closed cells. It is dropped, with a message on `stderr`, if `width < 9` or `height < 6`. |
| `frame_duration` | Seconds between the frames of the animation. |
| `is_perfect` | `True`: exactly one path between any two cells. `False`: dead-ends are opened to create loops, and open areas bigger than 2x2 are closed again. |
| `seed` | Integer seed. The same seed and parameters give the same maze. `None`: random. |

It returns a `Maze`, or `None` if the generation was interrupted with Ctrl+C. It
raises `ValueError` if a dimension is not positive, if `start` or `end` is
outside the maze, if `start == end`, or if `start` or `end` is inside the 42
pattern.

Every maze has walls on its borders, coherent walls between neighbours (a wall
is always closed or open on both sides) and every non-42 cell is reachable.

[↑ Back to table of contents](#table-of-contents)

## Accessing the maze

Coordinates inside the package are always `(row, col)`: the row grows
downwards and the column grows to the right.

```python
maze.width, maze.height       # size in cells
maze.start, maze.end          # (row, col)
maze.grid[row][col]           # list of lists of Cell
maze.get_cell(row, col)       # same as grid[row][col]
```

A `Cell` has:

| Attribute / method | Meaning |
|---|---|
| `row`, `col` | Position of the cell. |
| `north`, `east`, `south`, `west` | `True` if that wall is closed. |
| `is_42` | `True` if the cell belongs to the 42 pattern (all walls closed). |
| `position()` | `(row, col)`. |
| `hex()` | One hex digit with the closed walls: bit 0 north, 1 east, 2 south, 3 west. |

For example:

```python
cell = maze.get_cell(0, 0)
print(cell.north, cell.east, cell.south, cell.west)
print(cell.hex())             # e.g. 'd'
```

### Writing the maze

`maze.show(attribute, filename=None)` prints one `attribute` of every cell, row
by row. With `"hex"` it writes the usual maze file, after solving the maze:
the hex grid, an empty line, the entry and the exit as `x,y` (column, row), and
the shortest path with `N`, `E`, `S`, `W`.

```python
maze.show("hex", "maze.txt")  # to a file
maze.show("hex")              # to the terminal
```

[↑ Back to table of contents](#table-of-contents)

## Solving

```python
from mazegen.solve_maze import solve_maze, get_path

for _ in solve_maze(maze):    # BFS from maze.start to maze.end
    pass
path = get_path(maze)         # "ESSWN..." from start to end
```

`solve_maze()` is a generator that yields after each step, so you can draw the
search while it runs. After `get_path()`, the cells of the shortest path have
`cell.in_path == True`.

[↑ Back to table of contents](#table-of-contents)

## Drawing in the terminal

```python
from mazegen import render_maze

view = maze.get_graphical_view()
print(render_maze(view, maze.wcolor, maze.fcolor, show_path=True))
```

`render_maze()` turns the text drawing of `get_graphical_view()` into ANSI 24-bit
colours. `maze.wcolor` and `maze.fcolor` can be changed at any time, and
`COLORS` has some ready-made colours (`"red"`, `"green"`, `"purple"`, ...).

[↑ Back to table of contents](#table-of-contents)

## Public API

Everything below can be imported from `mazegen`:

| Name | What it is |
|---|---|
| `MazeGenerator` | Base class of the generators; its `creator()` builds the maze. |
| `DFSGenerator`, `KruskalGenerator`, `AldousBroderGenerator` | The three algorithms. |
| `Maze` | The grid of cells and the operations on it. |
| `Cell` | One cell and its four walls. |
| `render_maze`, `colorize_string` | Terminal colours. |
| `COLORS` | Dictionary of named `(r, g, b)` colours. |
| `ICON_42`, `icon_42_origin` | The 42 pattern and where it is placed. |

The solver is in `mazegen.solve_maze` (`solve_maze`, `get_path`).

[↑ Back to table of contents](#table-of-contents)

## Notes

- `creator()` prints the generation animation in the terminal, hides the cursor
  while it runs and clears the screen when it ends (with the `clear` / `cls`
  command). Use a very small `frame_duration` to make it almost instantaneous.
- The seed is applied with `random.seed(seed)`, which is global: it changes the
  state of Python's `random` module.
- Passing `is_perfect=False` removes most dead-ends. The ones that are closed in
  by the border or by the 42 pattern cannot be removed.

[↑ Back to table of contents](#table-of-contents)

## Building from the sources

You can build a wheel (`.whl`) either from inside `mazegen/` or from outside by
passing the path to the folder (e.g. `./mazegen` or `/path/to/mazegen`):

```
# With uv (inside mazegen/ or passing ./mazegen from outside)
uv build --wheel
uv build ./mazegen --wheel

# With pip wheel
pip wheel --no-deps . -w dist/
pip wheel --no-deps ./mazegen -w dist/

# With python -m build (requires: pip install build)
python -m build --wheel
python -m build --wheel ./mazegen
```

By default, these commands write `mazegen-1.0.0-py3-none-any.whl` to `dist/`
(or to another directory if you pass `--out-dir` / `-w` / `--outdir`). Passing a
path (such as `.`, `./mazegen`, or `/path/to/mazegen`) builds from local source
files; passing a bare package name instead resolves from a package index rather
than local edits.

[↑ Back to table of contents](#table-of-contents)

## License

See `LICENSE.md` at the root of the mazegen package.

[↑ Back to table of contents](#table-of-contents)
