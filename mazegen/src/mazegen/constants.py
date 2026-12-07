"""
Define shared constants, maze directions, colors, and cell representations.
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
