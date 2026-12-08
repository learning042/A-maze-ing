"""
Define shared constants, maze directions, colors, and cell representations.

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

from enum import Enum

NORTH = (-1, 0)
EAST = (0, 1)
SOUTH = (1, 0)
WEST = (0, -1)


DIRECTIONS = {
        "north": NORTH,
        "east": EAST,
        "south": SOUTH,
        "west": WEST
}


COLORS = {
    "white":     (236, 240, 241),
    "red":       (231, 76, 60),
    "green":     (46, 204, 113),
    "blue":      (52, 152, 219),
    "yellow":    (241, 196, 15),
    "orange":    (230, 126, 34),
    "purple":    (155, 89, 182),
    "cyan":      (26, 180, 180),
    "pink":      (253, 121, 168),
    "gray":      (127, 140, 141),
    "dark_gray": (52, 73, 94),
    "black":     (20, 20, 24),
}

ICON_42 = (
        "#   ###",
        "#     #",
        "### ###",
        "  # #  ",
        "  # ###"
)


class CellColorCharRepr(Enum):
    """Define character representations for different cell states."""

    FLOOR = " "
    WALL = "█"
    CELL_42 = "#"
    VISITED = "v"
    START = "s"
    END = "e"
    PATH = "-"
