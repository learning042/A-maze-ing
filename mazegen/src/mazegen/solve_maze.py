"""Provide maze-solving and shortest-path reconstruction utilities."""

from .maze import Maze
from .constants import DIRECTIONS
from .tuple_op import subtract_tuples
from typing import Generator


def solve_maze(maze: Maze) -> Generator[None, None, None]:
    """Solve a maze using breadth-first search, yielding during exploration."""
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
    """Reconstruct the path from the start to the exit using parent links."""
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
