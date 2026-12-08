"""Test suite for the A-Maze-ing project.

Run it from the root of the repository with::

    uv run pytest -q            # or: python -m pytest -q

The generated mazes are checked through the *output file*, using only the
rules of the subject (coherent walls, closed borders, connectivity, 42
pattern, no 3x3 open area, perfect / non-perfect, shortest path), so the
checks do not depend on the internals of the project.

Coordinates: ``ENTRY``/``EXIT`` and the output file use ``x,y`` (column,
row), while ``creator()`` and ``Maze`` take ``(row, col)``.

Copyright (C) 2026  Thiago Vieira | Jorge Miranda

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>

"""

import os
import random
import subprocess
import sys
import time
from collections import deque
from pathlib import Path
from typing import NamedTuple

import pytest

from mazegen import Cell
from mazegen import DisjointSet
from mazegen import Maze
from mazegen import (
    AldousBroderGenerator,
    DFSGenerator,
    KruskalGenerator,
    MazeGenerator,
)
from parsing import build_config, is_in_42
from mazegen import colorize_string
from mazegen import get_path, solve_maze
from mazegen.tuple_op import subtract_tuples, sum_tuples

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "a_maze_ing.py"

# The real functions, saved before the fixtures replace them.
REAL_RUN = subprocess.run
REAL_VIEW = Maze.get_graphical_view

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
ICON_CELLS = 18
MAX_DEAD_ENDS = 2
MOVES = {
    "N": (-1, 0, NORTH),
    "E": (0, 1, EAST),
    "S": (1, 0, SOUTH),
    "W": (0, -1, WEST),
}

GENERATORS: dict[str, type[MazeGenerator]] = {
    "DFS": DFSGenerator,
    "KRUSKAL": KruskalGenerator,
    "ALDOUS_BRODER": AldousBroderGenerator,
}


@pytest.fixture(autouse=True)
def quiet(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip sleeps, screen clearing and rendering to keep the tests fast."""
    monkeypatch.setattr(time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(subprocess, "run", lambda *_a, **_k: None)
    monkeypatch.setattr(Maze, "get_graphical_view", lambda _self: "")


# --------------------------------------------------------------------------
# Output file analysis (rules of the subject)
# --------------------------------------------------------------------------

class Parsed(NamedTuple):
    """Content of an output file."""

    grid: list[list[int]]
    entry: tuple[int, int]
    exit: tuple[int, int]
    path: str


def parse_coord(line: str) -> tuple[int, int]:
    """Parse an 'x,y' line."""
    x, y = line.split(",")
    return (int(x), int(y))


def parse_output(path: Path) -> Parsed:
    """Read an output file and check its layout."""
    text = path.read_text()
    assert text.endswith("\n"), "the last line must end with \\n"
    lines = text.split("\n")
    assert "" in lines, "missing empty line after the grid"
    blank = lines.index("")
    rows = lines[:blank]
    rest = lines[blank + 1:]
    assert len(rest) == 4 and rest[3] == "", (
        "expected entry, exit and path after the empty line, got "
        f"{rest!r}"
    )
    grid = [[int(char, 16) for char in row] for row in rows]
    return Parsed(grid, parse_coord(rest[0]), parse_coord(rest[1]), rest[2])


def neighbours(
        grid: list[list[int]], row: int, col: int
        ) -> list[tuple[int, int]]:
    """Return the cells reachable from (row, col) through open walls."""
    result = []
    for d_row, d_col, bit in MOVES.values():
        if not grid[row][col] & bit:
            n_row, n_col = row + d_row, col + d_col
            if 0 <= n_row < len(grid) and 0 <= n_col < len(grid[0]):
                result.append((n_row, n_col))
    return result


def distances(
        grid: list[list[int]], start: tuple[int, int]
        ) -> dict[tuple[int, int], int]:
    """Return the BFS distance from start to every reachable cell."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for cell in neighbours(grid, row, col):
            if cell not in dist:
                dist[cell] = dist[(row, col)] + 1
                queue.append(cell)
    return dist


def open_edges(grid: list[list[int]]) -> int:
    """Count the open walls between neighbouring cells."""
    height, width = len(grid), len(grid[0])
    edges = 0
    for row in range(height):
        for col in range(width):
            if col + 1 < width and not grid[row][col] & EAST:
                edges += 1
            if row + 1 < height and not grid[row][col] & SOUTH:
                edges += 1
    return edges


def has_3x3_open_area(grid: list[list[int]]) -> bool:
    """Return True if some 3x3 block has no wall inside it."""
    height, width = len(grid), len(grid[0])
    for row in range(height - 2):
        for col in range(width - 2):
            horizontal = all(
                not grid[r][c] & EAST
                for r in range(row, row + 3) for c in range(col, col + 2)
            )
            vertical = all(
                not grid[r][c] & SOUTH
                for r in range(row, row + 2) for c in range(col, col + 3)
            )
            if horizontal and vertical:
                return True
    return False


def avoidable_dead_ends(
        grid: list[list[int]], closed: set[tuple[int, int]]
        ) -> int:
    """Count dead-ends that the generator could have opened.

    A dead-end whose closed walls only face the border or the 42 pattern
    cannot be fixed (e.g. a corner next to the pattern), so it is ignored.
    """
    height, width = len(grid), len(grid[0])
    count = 0
    for row in range(height):
        for col in range(width):
            value = grid[row][col]
            if (row, col) in closed or bin(value).count("1") != 3:
                continue
            for d_row, d_col, bit in MOVES.values():
                n_row, n_col = row + d_row, col + d_col
                if (value & bit and 0 <= n_row < height
                        and 0 <= n_col < width
                        and (n_row, n_col) not in closed):
                    count += 1
                    break
    return count


def expects_42(width: int, height: int) -> bool:
    """Return True if the maze is big enough for the 42 pattern."""
    return width >= 9 and height >= 6


def assert_valid(
        parsed: Parsed,
        width: int,
        height: int,
        *,
        perfect: bool,
        pacman_rules: bool = True
        ) -> None:
    """Check a parsed output file against the rules of the subject."""
    grid = parsed.grid
    assert len(grid) == height
    assert all(len(row) == width for row in grid)

    for row in range(height):
        for col in range(width):
            if col + 1 < width:
                assert bool(grid[row][col] & EAST) == bool(
                    grid[row][col + 1] & WEST
                ), f"incoherent wall between ({row},{col}) and east"
            if row + 1 < height:
                assert bool(grid[row][col] & SOUTH) == bool(
                    grid[row + 1][col] & NORTH
                ), f"incoherent wall between ({row},{col}) and south"
    assert all(grid[0][c] & NORTH for c in range(width)), "open top border"
    assert all(grid[-1][c] & SOUTH for c in range(width)), "open bottom"
    assert all(grid[r][0] & WEST for r in range(height)), "open left border"
    assert all(grid[r][-1] & EAST for r in range(height)), "open right"

    closed = {
        (r, c) for r in range(height) for c in range(width)
        if grid[r][c] == 0xF
    }
    if expects_42(width, height):
        assert len(closed) == ICON_CELLS, "wrong 42 pattern"
    else:
        assert not closed, "isolated cells without the 42 pattern"

    entry_x, entry_y = parsed.entry
    exit_x, exit_y = parsed.exit
    assert 0 <= entry_x < width and 0 <= entry_y < height
    assert 0 <= exit_x < width and 0 <= exit_y < height
    assert parsed.entry != parsed.exit, "entry and exit must differ"
    assert (entry_y, entry_x) not in closed
    assert (exit_y, exit_x) not in closed

    free = {
        (r, c) for r in range(height) for c in range(width)
    } - closed
    dist = distances(grid, (entry_y, entry_x))
    assert set(dist) == free, "the maze is not fully connected"

    edges = open_edges(grid)
    if perfect:
        assert edges == len(free) - 1, "the maze is not perfect"
    elif pacman_rules:
        loops = edges - (len(free) - 1)
        assert loops >= 2, f"needs at least 2 loops, found {loops}"
        dead_ends = avoidable_dead_ends(grid, closed)
        assert dead_ends <= MAX_DEAD_ENDS, f"{dead_ends} dead-ends"
    assert not has_3x3_open_area(grid), "3x3 open area"

    assert set(parsed.path) <= set("NESW")
    row, col = entry_y, entry_x
    for letter in parsed.path:
        d_row, d_col, bit = MOVES[letter]
        assert not grid[row][col] & bit, f"path crosses a wall at {row},{col}"
        row, col = row + d_row, col + d_col
    assert (row, col) == (exit_y, exit_x), "the path does not reach the exit"
    assert len(parsed.path) == dist[(exit_y, exit_x)], "path is not shortest"


def generate(
        out: Path,
        algo: str,
        width: int,
        height: int,
        *,
        seed: int = 1,
        perfect: bool = True,
        start: tuple[int, int] = (0, 0),
        end: tuple[int, int] | None = None,
        ) -> Maze:
    """Generate a maze in-process and write its output file."""
    random.seed(seed)
    maze = GENERATORS[algo]().creator(
        width=width,
        height=height,
        end=end if end is not None else (height - 1, width - 1),
        start=start,
        frame_duration=0.0,
        is_perfect=perfect,
    )
    assert maze is not None
    maze.show("hex", str(out))
    return maze


# --------------------------------------------------------------------------
# Generators (checked through the output file)
# --------------------------------------------------------------------------

@pytest.mark.parametrize("size", [(15, 10), (20, 15), (9, 6), (10, 7)])
@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("algo", list(GENERATORS))
def test_generated_maze_is_valid(
        tmp_path: Path, algo: str, perfect: bool, size: tuple[int, int]
        ) -> None:
    """Every algorithm gives a valid maze in both modes."""
    width, height = size
    out = tmp_path / "maze.txt"
    generate(out, algo, width, height, perfect=perfect)
    assert_valid(parse_output(out), width, height, perfect=perfect)


@pytest.mark.parametrize("start", [(0, 0), (9, 14), (0, 14), (9, 0), (5, 0)])
@pytest.mark.parametrize("algo", list(GENERATORS))
def test_entry_and_exit_in_any_place(
        tmp_path: Path, algo: str, start: tuple[int, int]
        ) -> None:
    """The entry can be anywhere (corners included) and is written as x,y."""
    width, height = 15, 10
    end = (height - 1 - start[0], width - 1 - start[1])
    out = tmp_path / "maze.txt"
    generate(out, algo, width, height, start=start, end=end)
    parsed = parse_output(out)
    assert parsed.entry == (start[1], start[0])
    assert parsed.exit == (end[1], end[0])
    assert_valid(parsed, width, height, perfect=True)


@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("algo", list(GENERATORS))
@pytest.mark.parametrize("size", [(2, 1), (1, 2), (2, 2), (3, 3), (5, 5)])
def test_tiny_mazes_are_valid(
        tmp_path: Path, algo: str, perfect: bool, size: tuple[int, int]
        ) -> None:
    """Very small mazes (no 42 pattern) are still valid."""
    width, height = size
    out = tmp_path / "maze.txt"
    generate(out, algo, width, height, perfect=perfect)
    assert_valid(
        parse_output(out), width, height, perfect=perfect, pacman_rules=False
    )


@pytest.mark.parametrize("algo", list(GENERATORS))
def test_same_seed_gives_same_maze(tmp_path: Path, algo: str) -> None:
    """The seed makes the generation reproducible."""
    first, second = tmp_path / "a.txt", tmp_path / "b.txt"
    generate(first, algo, 15, 10, seed=7, perfect=False)
    generate(second, algo, 15, 10, seed=7, perfect=False)
    assert first.read_text() == second.read_text()


@pytest.mark.parametrize("algo", list(GENERATORS))
def test_different_seeds_give_different_mazes(
        tmp_path: Path, algo: str
        ) -> None:
    """Two different seeds do not give the same maze."""
    first, second = tmp_path / "a.txt", tmp_path / "b.txt"
    generate(first, algo, 15, 10, seed=1)
    generate(second, algo, 15, 10, seed=2)
    assert first.read_text() != second.read_text()


def test_small_maze_has_no_42_and_prints_an_error(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]
        ) -> None:
    """Too small for the 42 pattern: it is omitted with an error message."""
    generate(tmp_path / "maze.txt", "DFS", 8, 5)
    assert "42" in capsys.readouterr().err


def test_start_inside_42_is_refused(tmp_path: Path) -> None:
    """creator() refuses an entry or an exit inside the 42 pattern."""
    width, height = 15, 10
    cell = next(
        (r, c) for r in range(height) for c in range(width)
        if is_in_42(r, c, height, width)
    )
    with pytest.raises(ValueError):
        generate(tmp_path / "a.txt", "DFS", width, height, start=cell)
    with pytest.raises(ValueError):
        generate(tmp_path / "b.txt", "DFS", width, height, end=cell)


def test_creator_refuses_empty_maze() -> None:
    """A maze with a zero dimension is refused."""
    for width, height in [(0, 0), (0, 5), (5, 0)]:
        with pytest.raises(ValueError):
            DFSGenerator().creator(width=width, height=height, end=(0, 0))


# --------------------------------------------------------------------------
# Maze, Cell, solver, rendering
# --------------------------------------------------------------------------

@pytest.mark.parametrize(
    "closed, expected",
    [
        (set(), 0),
        ({"north"}, 1),
        ({"east"}, 2),
        ({"south"}, 4),
        ({"west"}, 8),
        ({"east", "south", "west"}, 14),
        ({"north", "east", "south", "west"}, 15),
    ],
)
def test_cell_hex(closed: set[str], expected: int) -> None:
    """Bit 0 north, 1 east, 2 south, 3 west; a closed wall is a 1."""
    cell = Cell(0, 0)
    for wall in ("north", "east", "south", "west"):
        setattr(cell, wall, wall in closed)
    assert len(cell.hex()) == 1
    assert int(cell.hex(), 16) == expected


def test_edit_wall_changes_both_cells() -> None:
    """Opening a wall opens it on both sides."""
    maze = Maze(width=2, height=2, end=(1, 1), frame_duration=0.0)
    first, second = maze.get_cell(0, 0), maze.get_cell(0, 1)
    maze.edit_wall(first, second, False)
    assert not first.east and not second.west
    maze.edit_wall(first, second, True)
    assert first.east and second.west


@pytest.mark.parametrize(
    "size",
    [(9, 6), (10, 6), (9, 7), (10, 7), (20, 20), (21, 15), (40, 25), (25, 40)],
)
def test_42_pattern_matches_the_config_validation(
        size: tuple[int, int]
        ) -> None:
    """add_42icon() and is_in_42() (used to check ENTRY/EXIT) agree."""
    width, height = size
    maze = Maze(width=width, height=height, end=(0, 0), frame_duration=0.0)
    maze.add_42icon()
    marked = {
        (cell.row, cell.col) for row in maze.grid for cell in row
        if cell.is_42
    }
    expected = {
        (r, c) for r in range(height) for c in range(width)
        if is_in_42(r, c, height, width)
    }
    assert len(marked) == ICON_CELLS
    assert marked == expected


def test_solver_finds_the_path() -> None:
    """BFS on a hand-made 2x2 maze."""
    maze = Maze(width=2, height=2, end=(1, 1), frame_duration=0.0)
    maze.edit_wall(maze.get_cell(0, 0), maze.get_cell(0, 1), False)
    maze.edit_wall(maze.get_cell(0, 1), maze.get_cell(1, 1), False)
    for _ in solve_maze(maze):
        pass
    assert get_path(maze) == "ES"
    assert maze.get_cell(0, 1).in_path


def test_solver_takes_the_shortest_path_with_loops() -> None:
    """With every wall open the path is a shortest one."""
    maze = Maze(width=3, height=3, end=(2, 2), frame_duration=0.0)
    for row in range(3):
        for col in range(3):
            if col + 1 < 3:
                maze.edit_wall(
                    maze.get_cell(row, col), maze.get_cell(row, col + 1),
                    False)
            if row + 1 < 3:
                maze.edit_wall(
                    maze.get_cell(row, col), maze.get_cell(row + 1, col),
                    False)
    for _ in solve_maze(maze):
        pass
    path = get_path(maze)
    assert len(path) == 4
    assert path.count("S") == 2 and path.count("E") == 2


def test_graphical_view_shape(tmp_path: Path) -> None:
    """The drawing has 2*height+1 lines of 2+5*width characters."""
    width, height = 12, 8
    maze = generate(tmp_path / "m.txt", "DFS", width, height)
    lines = REAL_VIEW(maze).rstrip("\n").split("\n")
    assert len(lines) == 2 * height + 1
    assert all(len(line) == 2 + 5 * width for line in lines)
    assert "sss" in REAL_VIEW(maze) and "eee" in REAL_VIEW(maze)


def test_colorize_string_wraps_colours() -> None:
    """Out of range colours wrap around modulo 256."""
    assert colorize_string("x", -50, 300, 10) == "\033[38;2;206;44;10mx\033[0m"
    assert colorize_string("x", 1, 2, 3, True) == "\033[48;2;1;2;3mx\033[0m"


def test_tuple_operations() -> None:
    """Sum and subtraction of coordinates."""
    assert sum_tuples((1, 2), (3, -4)) == (4, -2)
    assert subtract_tuples((1, 2), (3, -4)) == (-2, 6)


# --------------------------------------------------------------------------
# Disjoint set
# --------------------------------------------------------------------------

def test_disjoint_set_union_and_find() -> None:
    """Elements are joined by union and only then share a representative."""
    sets = DisjointSet([1, 2, 3, 4])
    assert len({sets.find(x) for x in (1, 2, 3, 4)}) == 4
    sets.union(1, 2)
    sets.union(3, 4)
    assert sets.find(1) == sets.find(2)
    assert sets.find(3) == sets.find(4)
    assert sets.find(1) != sets.find(3)
    sets.union(2, 3)
    assert len({sets.find(x) for x in (1, 2, 3, 4)}) == 1


def test_disjoint_set_survives_long_chains() -> None:
    """find() must not hit the recursion limit on a very long chain."""
    size = 5000
    sets = DisjointSet(list(range(size)))
    for item in range(size - 1):
        sets.union(item + 1, item)
    assert sets.find(0) == size - 1


# --------------------------------------------------------------------------
# Config parsing
# --------------------------------------------------------------------------

BASE_CONFIG: dict[str, str] = {
    "WIDTH": "20",
    "HEIGHT": "15",
    "ENTRY": "0,0",
    "EXIT": "19,14",
    "OUTPUT_FILE": "maze.txt",
    "PERFECT": "True",
}


def write_config(tmp_path: Path, **changes: str | None) -> Path:
    """Write a config file; a None value removes the key."""
    values: dict[str, str | None] = {**BASE_CONFIG, **changes}
    lines = [f"{key}={val}" for key, val in values.items() if val is not None]
    path = tmp_path / "config.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def test_valid_config_and_defaults(tmp_path: Path) -> None:
    """A valid config is accepted and the optional keys have defaults."""
    config = build_config(str(write_config(tmp_path)))
    assert (config.WIDTH, config.HEIGHT) == (20, 15)
    assert config.PERFECT is True
    assert config.ALGORITHM == "DFS"
    assert config.HAS_42 is True
    assert config.FRAME_DURATION > 0


def test_seed_is_random_when_omitted(tmp_path: Path) -> None:
    """Without SEED the mazes must differ from run to run."""
    config = build_config(str(write_config(tmp_path)))
    assert config.SEED is None
    config = build_config(str(write_config(tmp_path, SEED="5")))
    assert config.SEED == 5


def test_comments_and_blank_lines_are_ignored(tmp_path: Path) -> None:
    """Lines starting with # and empty lines are skipped."""
    path = write_config(tmp_path)
    path.write_text("# comment\n\n" + path.read_text() + "  # other\n")
    build_config(str(path))


@pytest.mark.parametrize("key", list(BASE_CONFIG))
def test_missing_required_key(tmp_path: Path, key: str) -> None:
    """Every mandatory key is required, and the error names it."""
    with pytest.raises(ValueError, match=key):
        build_config(str(write_config(tmp_path, **{key: None})))


def test_duplicated_key(tmp_path: Path) -> None:
    """A key cannot appear twice."""
    path = write_config(tmp_path)
    path.write_text(path.read_text() + "WIDTH=30\n")
    with pytest.raises(ValueError):
        build_config(str(path))


@pytest.mark.parametrize("line", ["WIDTH 20", "=20", "WIDTH=", "A=1=2"])
def test_invalid_line(tmp_path: Path, line: str) -> None:
    """Lines that are not KEY=VALUE are refused."""
    path = write_config(tmp_path)
    path.write_text(path.read_text() + line + "\n")
    with pytest.raises(ValueError):
        build_config(str(path))


@pytest.mark.parametrize(
    "key, value",
    [
        ("WIDTH", "0"), ("WIDTH", "-3"), ("WIDTH", "abc"), ("WIDTH", "2.5"),
        ("HEIGHT", "0"), ("HEIGHT", ""),
        ("PERFECT", "maybe"),
        ("ENTRY", "1"), ("ENTRY", "1,2,3"), ("ENTRY", "a,b"),
        ("ENTRY", "-1,0"),
        ("EXIT", "0,0"),          # same as ENTRY
        ("EXIT", "20,0"),         # x outside the maze
        ("EXIT", "0,15"),         # y outside the maze
        ("ENTRY", "99,99"),
        ("ALGORITHM", "BFS"),
        ("FRAME_DURATION", "0"), ("FRAME_DURATION", "fast"),
        ("SEED", "abc"),
        ("UNKNOWN_KEY", "1"),
    ],
)
def test_invalid_values(tmp_path: Path, key: str, value: str) -> None:
    """Invalid values give a ValueError, never a crash of another kind."""
    with pytest.raises(ValueError):
        build_config(str(write_config(tmp_path, **{key: value})))


@pytest.mark.parametrize("value, expected", [("True", True), ("False", False)])
def test_perfect_accepts_python_booleans(
    tmp_path: Path, value: str, expected: bool
) -> None:
    """PERFECT accepts only 'True' and 'False' (exact case)."""
    config = build_config(str(write_config(tmp_path, PERFECT=value)))
    assert config.PERFECT is expected


@pytest.mark.parametrize("value", ["true", "false", "yes", "no", "1", "0"])
def test_perfect_rejects_other_text_booleans(tmp_path: Path, value: str
                                             ) -> None:
    """Any other textual boolean is invalid."""
    with pytest.raises(ValueError):  # use your project's exception type
        build_config(str(write_config(tmp_path, PERFECT=value)))


def test_entry_inside_42_is_refused(tmp_path: Path) -> None:
    """ENTRY and EXIT cannot be in the 42 pattern (x,y coordinates)."""
    width, height = 20, 15
    x, y = next(
        (c, r) for r in range(height) for c in range(width)
        if is_in_42(r, c, height, width)
    )
    for key in ("ENTRY", "EXIT"):
        other = "EXIT" if key == "ENTRY" else "ENTRY"
        changes = {key: f"{x},{y}", other: "0,0" if key == "EXIT" else "19,14"}
        with pytest.raises(ValueError):
            build_config(str(write_config(tmp_path, **changes)))


def test_small_maze_disables_42(tmp_path: Path) -> None:
    """Below 9x6 the 42 pattern is switched off."""
    path = write_config(tmp_path, WIDTH="8", HEIGHT="5", EXIT="7,4")
    assert build_config(str(path)).HAS_42 is False


def test_missing_config_file(tmp_path: Path) -> None:
    """A missing file raises OSError (handled by main)."""
    with pytest.raises(OSError):
        build_config(str(tmp_path / "nope.txt"))


# --------------------------------------------------------------------------
# Command line (end to end)
# --------------------------------------------------------------------------

def run_cli(
        args: list[str], cwd: Path, stdin: str = "4\n"
        ) -> subprocess.CompletedProcess[str]:
    """Run `python a_maze_ing.py <args>` and capture everything."""
    env = {**os.environ, "TERM": "xterm", "PYTHONPATH": str(ROOT)}
    return REAL_RUN(
        [sys.executable, str(MAIN), *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
        timeout=180,
    )


def cli_config(tmp_path: Path, **changes: str | None) -> Path:
    """Write a small and fast config for the command line tests."""
    base: dict[str, str | None] = {
        "WIDTH": "12", "HEIGHT": "8", "EXIT": "11,7",
        "FRAME_DURATION": "0.0001", "SEED": "3",
    }
    return write_config(tmp_path, **{**base, **changes})


def assert_clean_exit(
        result: subprocess.CompletedProcess[str], code: int
        ) -> None:
    """Check the exit status and that Python did not crash."""
    assert result.returncode == code, result.stderr
    assert "Traceback" not in result.stderr, result.stderr


def test_cli_without_arguments(tmp_path: Path) -> None:
    """No argument: usage message and exit status 1."""
    result = run_cli([], tmp_path)
    assert_clean_exit(result, 1)
    assert "Usage" in result.stderr


def test_cli_too_many_arguments(tmp_path: Path) -> None:
    """Two arguments: usage message and exit status 1."""
    result = run_cli(["a.txt", "b.txt"], tmp_path)
    assert_clean_exit(result, 1)
    assert "Usage" in result.stderr


def test_cli_missing_config_file(tmp_path: Path) -> None:
    """A missing config file gives a clear message, not a traceback."""
    result = run_cli([str(tmp_path / "nope.txt")], tmp_path)
    assert_clean_exit(result, 1)
    assert result.stderr.strip()


def test_cli_config_is_a_directory(tmp_path: Path) -> None:
    """A directory instead of a file is handled."""
    assert_clean_exit(run_cli([str(tmp_path)], tmp_path), 1)


def test_cli_binary_config_file(tmp_path: Path) -> None:
    """A file that is not text is handled."""
    path = tmp_path / "config.txt"
    path.write_bytes(b"\xff\xfe\x00\x80WIDTH=\xff\n")
    assert_clean_exit(run_cli([str(path)], tmp_path), 1)


@pytest.mark.parametrize(
    "changes",
    [
        {"WIDTH": None},
        {"WIDTH": "abc"},
        {"WIDTH": "0"},
        {"ENTRY": "0,0", "EXIT": "0,0"},
        {"EXIT": "50,50"},
        {"ALGORITHM": "PRIM"},
        {"PERFECT": "maybe"},
        {"WIDTH": "1", "HEIGHT": "1", "EXIT": "0,0"},
    ],
)
def test_cli_invalid_configs(
        tmp_path: Path, changes: dict[str, str | None]
        ) -> None:
    """Invalid or impossible parameters give a message and status 1."""
    result = run_cli([str(cli_config(tmp_path, **changes))], tmp_path)
    assert_clean_exit(result, 1)
    assert result.stderr.strip()


def test_cli_unwritable_output_file(tmp_path: Path) -> None:
    """If the output file cannot be created the program exits cleanly."""
    bad = str(tmp_path / "missing_dir" / "maze.txt")
    result = run_cli([str(cli_config(tmp_path, OUTPUT_FILE=bad))], tmp_path)
    assert_clean_exit(result, 1)


@pytest.mark.parametrize("perfect", ["True", "False"])
@pytest.mark.parametrize("algo", list(GENERATORS))
def test_cli_generates_a_valid_maze(
        tmp_path: Path, algo: str, perfect: str
        ) -> None:
    """The whole program writes a valid output file in every mode."""
    config = cli_config(tmp_path, ALGORITHM=algo, PERFECT=perfect)
    assert_clean_exit(run_cli([str(config)], tmp_path), 0)
    parsed = parse_output(tmp_path / "maze.txt")
    assert parsed.entry == (0, 0) and parsed.exit == (11, 7)
    assert_valid(parsed, 12, 8, perfect=perfect == "True")


def test_cli_same_seed_same_output(tmp_path: Path) -> None:
    """Two runs with the same SEED write the same file."""
    config = cli_config(tmp_path, PERFECT="False")
    outputs = []
    for _ in range(2):
        assert_clean_exit(run_cli([str(config)], tmp_path), 0)
        outputs.append((tmp_path / "maze.txt").read_text())
    assert outputs[0] == outputs[1]


def test_cli_without_seed_changes_between_runs(tmp_path: Path) -> None:
    """Without SEED each run gives a different maze."""
    config = cli_config(tmp_path, SEED=None, WIDTH="20", HEIGHT="15",
                        EXIT="19,14")
    outputs = set()
    for _ in range(3):
        assert_clean_exit(run_cli([str(config)], tmp_path), 0)
        outputs.add((tmp_path / "maze.txt").read_text())
    assert len(outputs) > 1


def test_cli_menu(tmp_path: Path) -> None:
    """Regenerate, hide/show the path, change colours, then quit."""
    config = cli_config(tmp_path)
    keys = "1\n2\n2\n3\n0\n1\n4\n"
    result = run_cli([str(config)], tmp_path, stdin=keys)
    assert_clean_exit(result, 0)
    assert_valid(parse_output(tmp_path / "maze.txt"), 12, 8, perfect=True)


def test_cli_menu_invalid_input(tmp_path: Path) -> None:
    """Letters and out of range numbers do not crash the menu."""
    config = cli_config(tmp_path)
    result = run_cli([str(config)], tmp_path, stdin="abc\n9\n0\n-1\n4\n")
    assert_clean_exit(result, 0)


def test_cli_end_of_input_quits(tmp_path: Path) -> None:
    """Ctrl+D / closed stdin quits like option 4."""
    result = run_cli([str(cli_config(tmp_path))], tmp_path, stdin="")
    assert_clean_exit(result, 0)
