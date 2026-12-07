# mazegen

A small, dependency-free Python package to **generate, solve and render
rectangular mazes**. It ships three generation algorithms (DFS, Kruskal and
Aldous-Broder), a breadth-first shortest-path solver, a hexadecimal file
exporter and an ANSI true-colour terminal renderer.

- Python 3.10
- No runtime dependencies
- Fully typed

## Installation

From the built wheel:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
# or, with uv
uv add ./mazegen-1.0.0-py3-none-any.whl
```

Building it from source (needs [uv](https://docs.astral.sh/uv/)):

```bash
cd mazegen
uv build            # creates dist/mazegen-1.0.0-py3-none-any.whl and .tar.gz
```

## Quick start

```python
from mazegen import DFSGenerator

maze = DFSGenerator().creator(
    width=20,
    height=10,
    start=(0, 0),          # (row, col)
    end=(9, 19),           # (row, col)
    is_perfect=True,
    seed=42,
    frame_duration=0.001,
)

maze.show("hex", "maze.txt")   # writes the maze + shortest path to maze.txt
```

> `creator` animates the generation in the terminal (it clears the screen and
> hides the cursor while it runs). Use a very small `frame_duration` to make it
> nearly instant.

> **Coordinates:** inside the package everything is `(row, col)` with `(0, 0)`
> at the top-left corner. The output file written by `show` uses `x,y`
> (`col,row`), as the 42 subject requires.

## Generating a maze

All generators inherit from `MazeGenerator` and share the same entry point:

```python
MazeGenerator.creator(
    width, height, end,
    start=(0, 0),
    wcolor=COLORS["yellow"],
    fcolor=COLORS["blue"],
    has_42=True,
    frame_duration=0.001,
    is_perfect=True,
    seed=None,
) -> Maze | None
```

| Parameter        | Type                  | Description |
|------------------|-----------------------|-------------|
| `width`          | `int`                 | Number of columns (> 0) |
| `height`         | `int`                 | Number of rows (> 0) |
| `end`            | `tuple[int, int]`     | `(row, col)` of the exit |
| `start`          | `tuple[int, int]`     | `(row, col)` of the entry. Must differ from `end` |
| `wcolor`         | `tuple[int, int, int]`| RGB colour of walls |
| `fcolor`         | `tuple[int, int, int]`| RGB colour of floor |
| `has_42`         | `bool`                | Draw the 42 icon in the middle (only if width >= 9 and height >= 6) |
| `frame_duration` | `float`               | Seconds between animation frames |
| `is_perfect`     | `bool`                | `True`: exactly one path between any two cells. `False`: loops are added |
| `seed`           | `int \| None`         | Seed for reproducible mazes |

It returns a `Maze`, or `None` if the user interrupted the generation with
`Ctrl+C`. Invalid arguments raise `ValueError`.

Available generators:

| Class                   | Algorithm        | Character |
|-------------------------|------------------|-----------|
| `DFSGenerator`          | Recursive backtracker | Long winding corridors, fast |
| `KruskalGenerator`      | Randomised Kruskal (union-find) | Many short dead ends |
| `AldousBroderGenerator` | Random walk      | Unbiased, slow |

### Writing your own algorithm

Subclass `MazeGenerator` and implement `generator`. It receives the `Maze`,
removes walls with `maze.edit_wall(cell_a, cell_b, False)` and **yields the maze
after each change** (that is what drives the animation):

```python
import random
from collections.abc import Generator
from mazegen import MazeGenerator, Maze


class MyGenerator(MazeGenerator):
    def generator(self, maze: Maze) -> Generator[Maze, None, Maze]:
        stack = [maze.get_cell(*maze.start)]
        maze.mark_visited(*maze.start)
        while stack:
            current = stack[-1]
            options = maze.return_available_neighbors(current)
            if not options:
                stack.pop()
                continue
            nxt = random.choice(options)
            nxt.mark_visited()
            maze.edit_wall(current, nxt, False)
            stack.append(nxt)
            yield maze
        return maze
```

## The `Maze` structure

`maze.grid` is a list of rows, each row a list of `Cell`. Use
`maze.get_cell(row, col)` or `maze.grid[row][col]`.

```python
cell = maze.get_cell(0, 0)

cell.north, cell.east, cell.south, cell.west   # True = wall is closed
cell.position()                                # (row, col)
cell.hex()                                     # 'f', 'a', ... see below
cell.is_42                                     # part of the 42 icon?
cell.is_deadend()                              # three or more walls closed?
```

`cell.hex()` is one hex digit: `north = 1`, `east = 2`, `south = 4`, `west = 8`,
added together for every closed wall.

Other useful `Maze` attributes and methods:

| Member | Description |
|--------|-------------|
| `width`, `height`, `start`, `end` | Maze parameters |
| `wcolor`, `fcolor` | Current wall / floor RGB colours (you can change them) |
| `edit_wall(a, b, state)` | Close (`True`) or open (`False`) the wall between two adjacent cells |
| `return_available_neighbors(cell)` | Unvisited, non-42 neighbours |
| `get_graphical_view()` | The maze as a string of block characters |
| `show(attribute, filename=None, ...)` | Export the maze, see below |
| `pacman()` | Open walls at dead ends to create loops |

## Solving and exporting

```python
maze.show("hex", "maze.txt")
```

writes:

```
bd5539555157          <- one line per row, one hex digit per cell
c3f96afff853
...

0,0                   <- entry as x,y
11,7                  <- exit as x,y
SESSSWSEENESSEESENESENESENNESS    <- shortest path (N/E/S/W)
```

If `filename` is `None` the same content is printed to stdout.
Pass `solving_animation=True` to watch the BFS run in the terminal.

To get the solution as a string in your own code:

```python
from mazegen.solve_maze import solve_maze, get_path

for _ in solve_maze(maze):   # BFS is a generator, it must be exhausted
    pass
print(get_path(maze))        # e.g. "SESSSWSEENESSEESENESENESENNESS"
```

After `get_path`, every cell on the solution has `cell.in_path == True`.

## Rendering in the terminal

```python
from mazegen import render_maze, COLORS

print(render_maze(maze.get_graphical_view(), COLORS["purple"], COLORS["black"],
                  show_path=True))
```

`COLORS` is a dict of named RGB tuples (`white`, `red`, `green`, `blue`,
`yellow`, `orange`, `purple`, `cyan`, `pink`, `gray`, `dark_gray`, `black`).
`colorize_string(text, r, g, b, is_background=False)` wraps any text in an ANSI
24-bit colour escape.

## Public API

```python
from mazegen import (
    Cell, Maze,
    MazeGenerator, DFSGenerator, KruskalGenerator, AldousBroderGenerator,
    render_maze, colorize_string,
    COLORS, ICON_42, icon_42_origin,
)
```

`DisjointSet` (generic union-find with path compression) lives in
`mazegen.disjoint_set` and can be used on its own.

## Requirements and limits

- A terminal that understands ANSI escape codes and 24-bit colour.
- The generation animation always runs; there is currently no "silent" mode other
  than a tiny `frame_duration`.
- Cells inside the 42 icon stay fully closed and are never part of the maze.
