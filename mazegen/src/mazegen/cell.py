"""
Define the Cell class used to represent individual maze cells.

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

from .constants import DIRECTIONS


class Cell:
    """Represent a 2D maze cell and its walls.

    Each cell is a square with four independently configurable walls.
    """

    def __init__(self, row: int, col: int) -> None:
        """Initialize an unvisited cell with all four walls closed.

        Args:
            row: Row of the cell in the grid.
            col: Column of the cell in the grid.
        """
        self.row = row
        self.col = col
        self.north = True
        self.east = True
        self.south = True
        self.west = True
        self.visited = False
        self.is_42 = False
        self.parent: None | Cell = None
        self.in_path: bool = False

    def position(self) -> tuple[int, int]:
        """Return the coordinates of the cell.

        Returns:
            The position as (row, column).
        """
        return (self.row, self.col)

    def hex(self) -> str:
        """Encode the closed walls of the cell as a hexadecimal digit.

        Bits: north = 1, east = 2, south = 4, west = 8.

        Returns:
            A single lowercase hexadecimal digit, from "0" to "f".
        """
        return hex(self.north + 2*self.east + 4*self.south + 8*self.west)[2:]

    def edit_wall_from_cell(
            self,
            direction: tuple[int, int],
            state: bool
            ) -> None:
        """Open or close the wall that faces a direction.

        Only this cell is changed, not its neighbor.

        Args:
            direction: One of NORTH, EAST, SOUTH or WEST, as a (row, column)
                offset.
            state: True to close the wall, False to open it.

        Returns:
            None.

        Raises:
            StopIteration: If direction is not one of the four directions.
        """
        wall = next(w for w in DIRECTIONS.keys() if DIRECTIONS[w] == direction)
        setattr(self, wall, state)

    def mark_visited(self) -> None:
        """Mark the cell as visited.

        Returns:
            None.
        """
        self.visited = True

    def is_deadend(self) -> bool:
        """Check whether the cell is closed on at least three sides.

        Returns:
            True if three or four walls are closed, else False.
        """
        return self.north + self.east + self.south + self.west > 2
