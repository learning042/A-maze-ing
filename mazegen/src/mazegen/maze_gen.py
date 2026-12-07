"""Implement maze generation algorithms and their common interface."""

from .maze import Maze
from abc import ABC, abstractmethod
from collections.abc import Generator
from .cell import Cell
from .disjoint_set import DisjointSet
from .tuple_op import sum_tuples
from .render import render_maze
from .constants import NORTH, EAST, SOUTH, WEST, COLORS

import random
import time
import os
import subprocess
import sys


class MazeGenerator(ABC):
    """Define the common interface and creation process for maze generators."""

    @abstractmethod
    def generator(self,
                  maze: Maze,
                  ) -> Generator[Maze, None, Maze]:
        """Generate a maze incrementally, yielding each intermediate state."""
        ...

    def creator(self,
                width: int,
                height: int,
                end: tuple[int, int],
                start: tuple[int, int] = (0, 0),
                wcolor: tuple[int, int, int] = COLORS["yellow"],
                fcolor: tuple[int, int, int] = COLORS["blue"],
                has_42: bool = True,
                frame_duration: float = 0.001,
                is_perfect: bool = True,
                seed: int | None = None
                ) -> Maze | None:
        """
        Create and animate a maze using the selected generation algorithm.
        """
        if width <= 0 or height <= 0:
            raise ValueError("Maze dimensions must be positive")
        for (name, (row, col)) in (("start", start), ("end", end)):
            if not (0 <= row < height or 0 <= col < width):
                raise ValueError(f"'{name} {(row, col)} is outside the maze")
        if start == end:
            raise ValueError("start and end must be different")
        if seed:
            random.seed(seed)
        maze = Maze(width, height, end, start, wcolor, fcolor, frame_duration)
        if width < 9 or height < 6:
            has_42 = False
            print("Maze dimensions too small for 42 pattern", file=sys.stderr)
            print("Continuing without 42 pattern...", file=sys.stderr)
            try:
                time.sleep(1.5)
            except KeyboardInterrupt:
                pass
        if has_42:
            maze.add_42icon()
        if maze.get_cell(*start).is_42:
            raise ValueError("Start cannot be in 42 pattern")
        if maze.get_cell(*maze.end).is_42:
            raise ValueError("End cannot be in 42 pattern")
        # clean once and hide the cursor
        sys.stdout.write("\033[2J\033[?25l")
        for snapshot in self.generator(maze):
            frame = snapshot.get_graphical_view().replace("\n", "\n\r")
            # CSI n ; m H
            # Moves the cursor to row n, column m. The values are 1-based, and
            # default to 1 (top left corner) if omitted.
            print("\033[H" + render_maze(frame, wcolor, fcolor))
            try:
                time.sleep(snapshot.frame_duration)
            except KeyboardInterrupt:
                print("\033[?25h\n")
                return None
        if maze is not None and not is_perfect:
            maze.pacman()
        # Shows the cursor
        print("\033[?25h\n")
        subprocess.run(["cls" if os.name == "nt" else "clear"])
        maze.turn_all_cells_unvisited()
        return maze


class DFSGenerator(MazeGenerator):
    """Generate mazes using depth-first search."""

    def generator(self,
                  maze: Maze,
                  ) -> Generator[Maze, None, Maze]:
        """Generate a maze by exploring unvisited neighbors with a stack."""
        stack = [maze.get_cell(*maze.start)]
        maze.mark_visited(*maze.start)
        while stack:
            current = stack[-1]
            neighbors = maze.return_available_neighbors(current)
            if not neighbors:
                stack.pop()
            else:
                next_cell = random.choice(neighbors)
                next_cell.mark_visited()
                maze.edit_wall(current, next_cell, False)
                stack.append(next_cell)
                yield maze
        return maze


class KruskalGenerator(MazeGenerator):
    """Generate mazes using Kruskal's algorithm."""

    def generator(self,
                  maze: Maze
                  ) -> Generator[Maze, None, Maze]:
        """Generate a maze by connecting cells from distinct sets."""
        cell_set = DisjointSet([cell for row in maze.grid for cell in row])
        walls = maze.get_walls()
        while walls:
            random_wall = walls.pop(random.randrange(len(walls)))
            cell1, cell2 = random_wall
            if ((not cell1.is_42 and not cell2.is_42
                    and cell_set.find(cell1) != cell_set.find(cell2))):
                maze.edit_wall(cell1, cell2, False)
                cell_set.union(cell1, cell2)
                yield maze
        return maze


class AldousBroderGenerator(MazeGenerator):
    """Generate mazes using the Aldous-Broder random walk."""

    def generator(self,
                  maze: Maze
                  ) -> Generator[Maze, None, Maze]:
        """Generate a maze by opening walls when visiting new cells."""
        maze.turn_all_cells_unvisited()
        maze.mark_visited(*maze.start)
        curr = maze.get_cell(*maze.start)
        curr.mark_visited()
        remaining = sum(not cell.visited and not cell.is_42
                        for row in maze.grid for cell in row)
        while remaining:
            position = curr.position()
            neighbors: list[Cell] = []
            for direction in (NORTH, EAST, SOUTH, WEST):
                cell_position = sum_tuples(position, direction)
                if cell_position[0] < 0 or cell_position[1] < 0:
                    continue
                try:
                    cell = maze.grid[cell_position[0]][cell_position[1]]
                except IndexError:
                    continue
                if not cell.is_42:
                    neighbors.append(cell)
            next_cell = random.choice(neighbors)
            if not next_cell.visited:
                maze.edit_wall(curr, next_cell, False)
                next_cell.mark_visited()
                remaining -= 1
                yield maze
            curr = next_cell
        return maze
