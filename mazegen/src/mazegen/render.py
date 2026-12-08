"""
Provide ANSI color formatting and maze rendering utilities.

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

from .constants import CellColorCharRepr


def colorize_string(
        text: str,
        red: int,
        green: int,
        blue: int,
        is_background: bool = False
        ) -> str:
    """Wrap a string in a 24-bit ANSI color sequence.

    Args:
        text: String to color.
        red: Red channel, taken modulo 256.
        green: Green channel, taken modulo 256.
        blue: Blue channel, taken modulo 256.
        is_background: Color the background instead of the text.

    Returns:
        The text between the color sequence and a reset sequence.
    """
    red = red % 256
    green = green % 256
    blue = blue % 256
    return (
            f"\033[{38 + is_background * 10};"
            f"2;{red};{green};{blue}m{text}\033[0m"
            )


def render_maze(
        maze_representation: str,
        rgb_wall: tuple[int, int, int],
        rgb_floor: tuple[int, int, int],
        show_path: bool = True
        ) -> str:
    """Color a maze drawing for the terminal.

    Args:
        maze_representation: Drawing from Maze.get_graphical_view().
        rgb_wall: Wall color as an (r, g, b) tuple.
        rgb_floor: Floor color as an (r, g, b) tuple.
        show_path: If False, draw path cells as plain floor.

    Returns:
        The drawing with ANSI color sequences.
    """
    result = ""
    red_wall, green_wall, blue_wall = rgb_wall
    red_floor, green_floor, blue_floor = rgb_floor
    for char in maze_representation:
        if (char == CellColorCharRepr.FLOOR.value or
           (char == CellColorCharRepr.PATH.value and not show_path)):
            result += colorize_string(
                                      " ",
                                      red_floor,
                                      green_floor,
                                      blue_floor,
                                      True
                                      )
        elif char == CellColorCharRepr.VISITED.value:
            result += colorize_string(
                                      "█",
                                      red_floor,
                                      green_floor + 50,
                                      blue_floor + 20
                                      )
        elif char == CellColorCharRepr.PATH.value:
            result += colorize_string(
                                      "█",
                                      red_floor - 70,
                                      green_floor - 10,
                                      blue_floor - 50
                                      )
        elif char == CellColorCharRepr.CELL_42.value:
            result += colorize_string(
                                      "█",
                                      red_wall - 20,
                                      green_wall - 20,
                                      blue_wall - 20
                                      )
        elif char == CellColorCharRepr.START.value:
            result += colorize_string(
                                      " ",
                                      red_floor - 30,
                                      green_floor + 30,
                                      blue_floor + 50,
                                      True
                                      )
        elif char == CellColorCharRepr.END.value:
            result += colorize_string(
                                      " ",
                                      red_floor + 70,
                                      green_floor - 100,
                                      blue_floor - 30,
                                      True
                                      )
        else:
            result += colorize_string(char, red_wall, green_wall, blue_wall)
    return result
