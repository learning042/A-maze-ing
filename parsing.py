"""
Configuration parsing, validation, and interactive color selection.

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

import readline  # noqa: F401
from pydantic import (
    BaseModel,
    PositiveInt,
    NonNegativeInt,
    PositiveFloat,
    model_validator,
    field_validator,
    ConfigDict
)
from typing import Literal, Optional
from mazegen import COLORS, ICON_42, icon_42_origin, colorize_string


def is_in_42(
        row: NonNegativeInt,
        col: NonNegativeInt,
        height: PositiveInt,
        width: PositiveInt
        ) -> bool:
    """Check whether a maze coordinate overlaps the 42 icon.

    Args:
        row: Row of the coordinate.
        col: Column of the coordinate.
        height: Maze height in cells.
        width: Maze width in cells.

    Returns:
        True if the coordinate is a filled cell of the icon, else False.
    """
    row_origin, col_origin = icon_42_origin(height, width)
    row_icon = row - row_origin
    col_icon = col - col_origin
    return (
            0 <= row_icon < len(ICON_42)
            and 0 <= col_icon < len(ICON_42[0])
            and ICON_42[row_icon][col_icon] == "#"
    )


class ConfigModel(BaseModel):
    """Validate and store maze configuration parameters."""

    model_config = ConfigDict(extra="forbid")
    WIDTH: PositiveInt
    HEIGHT: PositiveInt
    ENTRY: tuple[NonNegativeInt, NonNegativeInt]
    EXIT: tuple[NonNegativeInt, NonNegativeInt]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: Optional[int] = None
    ALGORITHM: Literal["DFS", "KRUSKAL", "ALDOUS_BRODER"] = "DFS"
    HAS_42: bool = True
    FRAME_DURATION: PositiveFloat = 0.01

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def parse_coord(cls, value: str) -> tuple[int, int]:
        """Parse an "x,y" string into (row, column) order.

        Args:
            value: Coordinate written as "x,y". Non-string values are not
                parsed.

        Returns:
            The coordinate as (row, column), or value unchanged if it is not a
            string.

        Raises:
            ValueError: If the string is not two comma-separated integers.
        """
        if isinstance(value, str):
            parts = value.split(",")
            if len(parts) != 2:
                raise ValueError(
                    f"Incorrect format of '{value}'" +
                    " it should be 'int,int' format"
                )
            x, y = int(parts[0]), int(parts[1])
            return (y, x)  # stores as (row, col)
        return value

    @field_validator("PERFECT", "HAS_42", mode="before")
    @classmethod
    def parse_booleans(cls, value: str) -> bool:
        """Convert the string "True" or "False" into a boolean.

        Args:
            value: Raw value of the PERFECT/HAS_42 key.

        Returns:
            True if value is "True", False if it is "False".

        Raises:
            ValueError: If value is anything else.
        """
        if value not in ("True", "False"):
            raise ValueError(f"'{value}' must be 'True' or 'False'")
        return value == "True"

    @model_validator(mode="after")
    def check_entry_exit(self) -> "ConfigModel":
        """Validate the maze endpoints against the maze size and the 42 icon.

        HAS_42 is set to False if the maze is too small for the icon.

        Returns:
            The validated model itself.

        Raises:
            ValueError: If the endpoints are equal, outside the maze or inside
                the 42 icon.
        """
        if self.ENTRY == self.EXIT:
            raise ValueError("'ENTRY' and 'EXIT' must be different")
        for coord in ("ENTRY", "EXIT"):
            row, col = getattr(self, coord)
            if row >= self.HEIGHT or col >= self.WIDTH:
                raise ValueError(f"'{coord}' must be inside the maze")
        if self.WIDTH < 9 or self.HEIGHT < 6:
            self.HAS_42 = False
        if self.HAS_42:
            if is_in_42(*self.ENTRY, self.HEIGHT, self.WIDTH):
                raise ValueError("'ENTRY' must not be in the 42 icon")
            if is_in_42(*self.EXIT, self.HEIGHT, self.WIDTH):
                raise ValueError("'EXIT' must not be in the 42 icon")
        return self


def is_readable_line(line: str) -> bool:
    """Determine whether a configuration line holds a key-value pair.

    Args:
        line: Raw line from the configuration file.

    Returns:
        False for blank lines and comments, True for key-value lines.

    Raises:
        ValueError: If the line is neither of those.
    """
    line = line.strip()
    is_comment = line.startswith("#")
    if is_comment or not line:
        return False
    if (
            line.count("=") != 1
            or line.startswith("=")
            or line.endswith("=")
    ):
        raise ValueError(f"Invalid line in config file: '{line}'")
    return True


def find_duplicate(keys: list[str]) -> str | None:
    """Find the first key that appears more than once.

    Args:
        keys: Keys in the order they were read.

    Returns:
        The first duplicated key, or None if all keys are unique.
    """
    seen = set()
    for key in keys:
        if key in seen:
            return key
        else:
            seen.add(key)
    return None


def check_required_keys(config_dict: dict[str, str]) -> None:
    """Check that every required configuration key is present.

    Args:
        config_dict: Mapping of configuration keys to raw values.

    Returns:
        None.

    Raises:
        ValueError: If one or more required keys are missing.
    """
    REQUIRED_KEYS = (
            "WIDTH",
            "HEIGHT",
            "ENTRY",
            "EXIT",
            "OUTPUT_FILE",
            "PERFECT"
    )
    missing = tuple(key for key in REQUIRED_KEYS if key not in config_dict)
    if missing:
        raise ValueError(f"Missing {', '.join(missing)} in config file")


def build_config_dict(config_file: str) -> dict[str, str]:
    """Read a configuration file into a dictionary.

    Args:
        config_file: Path of the configuration file.

    Returns:
        Mapping of stripped keys to stripped string values.

    Raises:
        OSError: If the file cannot be opened or read.
        UnicodeDecodeError: If the file cannot be decoded as text.
        ValueError: If a line is invalid, a key is duplicated or a required
            key is missing.
    """
    with open(config_file, "r") as file:
        pairs = [
                    line.split("=")
                    for line in file
                    if is_readable_line(line)
        ]
    keys = [key.strip() for key, _ in pairs]
    duplicate = find_duplicate(keys)
    if duplicate is not None:
        raise ValueError(f"Duplicated key {duplicate} in file '{config_file}'")
    config = {key.strip(): value.strip() for key, value in pairs}
    check_required_keys(config)
    return config


def build_config(config_file: str) -> ConfigModel:
    """Build a validated configuration model from a file.

    Args:
        config_file: Path of the configuration file.

    Returns:
        The validated configuration.

    Raises:
        OSError: If the file cannot be opened or read.
        ValueError: If the file content or any value is invalid.
    """
    return ConfigModel.model_validate(build_config_dict(config_file))


def choices(colors: tuple[str, ...]) -> str:
    """Format the available colors as a numbered selection list.

    Args:
        colors: Color names, each of them a key of COLORS.

    Returns:
        The list, with a color sample per line, followed by a prompt.
    """
    result = ""
    for index, color in enumerate(colors):
        result += (f"{index} - {color}"
                   f"({colorize_string('██', *COLORS[color])})\n")
    result += "Choose a number: "
    return result


def choose_colors() -> tuple[str, str]:
    """Prompt the user to select the wall and floor colors.

    Returns:
        The names of the chosen colors as (wall, floor).

    Raises:
        ValueError: If the answer is not an integer.
        IndexError: If the number is out of range.
        EOFError: If the input stream is closed.
        KeyboardInterrupt: If the user presses Ctrl+C.
    """
    colors = (
        "yellow",
        "orange",
        "purple",
        "cyan",
        "pink",
        "gray",
        "dark_gray",
        "black"
    )
    input_display = choices(colors)
    color_wall = colors[int(input(
                    "Select wall color\n"
                    f"{input_display}"
                    ).strip().lower())
    ]
    color_floor = colors[int(input(
                    "Select floor color\n"
                    f"{input_display}"
                    ).strip().lower())
    ]

    return (color_wall, color_floor)
