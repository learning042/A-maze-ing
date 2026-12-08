"""
Provide maze-solving and shortest-path reconstruction utilities.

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

from .maze import Maze
from .constants import DIRECTIONS
from .tuple_op import subtract_tuples
from typing import Generator


def solve_maze(maze: Maze) -> Generator[None, None, None]:
    """Search from the start to the exit with breadth-first search.

    The search sets the visited and parent attributes of the cells.

    Args:
        maze: Maze to solve.

    Yields:
        None, each time a new cell is discovered.
    """
    maze.reset_path()
    maze.turn_all_cells_unvisited()
    start = maze.get_cell(*maze.start)
    end = maze.get_cell(*maze.end)
    start.mark_visited()
    queue = [maze.get_cell(*maze.start)]
    while queue:
        current = queue.pop(0)
        if current == end:
            return
        neighbors = maze.return_available_moves(current)
        for neighbor in neighbors:
            neighbor.mark_visited()
            neighbor.parent = current
            queue.append(neighbor)
            yield


def get_path(maze: Maze) -> str:
    """Rebuild the shortest path by following parent links from the exit.

    Call this after solve_maze() has been fully consumed. The cells on
    the path get in_path set to True.

    Args:
        maze: Solved maze.

    Returns:
        Moves from start to exit as a string of "N", "E", "S" and "W".
        It is empty if the exit was not reached.
    """
    path = ""
    curr = maze.get_cell(*maze.end)
    curr.in_path = True
    while curr.parent is not None:
        delta = subtract_tuples(curr.position(), curr.parent.position())
        path += next(
                k[0].capitalize()
                for k, v in DIRECTIONS.items()
                if v == delta
                )
        curr = curr.parent
        curr.in_path = True
    path = path[::-1]
    return path
