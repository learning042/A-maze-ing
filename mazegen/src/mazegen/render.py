"""Provide ANSI color formatting and maze rendering utilities."""

from .constants import CellColorCharRepr


def colorize_string(
        text: str,
        red: int,
        green: int,
        blue: int,
        is_background: bool = False
        ) -> str:
    """Apply an RGB foreground or background color to a string."""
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
    """Render a maze representation using RGB colors for its elements."""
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
