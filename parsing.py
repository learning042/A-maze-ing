"""Configuration parsing, validation, and interactive color selection."""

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
    """Check whether a maze coordinate overlaps the 42 icon."""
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
        """Parse coordinates and convert them to (row, column) order."""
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

    @field_validator("PERFECT", mode="before")
    @classmethod
    def parse_perfect(cls, value: str) -> bool:
        """Accept only 'True' or 'False' as boolean values."""
        if value not in ("True", "False"):
            raise ValueError("'PERFECT' must be 'True' or 'False'")
        return value == "True"

    @model_validator(mode="after")
    def check_entry_exit(self) -> "ConfigModel":
        """Validate maze endpoints and their compatibility with the 42 icon."""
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
    """Determine whether a configuration line contains a key-value pair."""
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


# talvez trocar isso para dar uma lista de duplicatas
def find_duplicate(keys: list[str]) -> str | None:
    """Return the first duplicated key, or None if all keys are unique."""
    seen = set()
    for key in keys:
        if key in seen:
            return key
        else:
            seen.add(key)
    return None


def check_required_keys(config_dict: dict[str, str]) -> None:
    """Raise an error if any required configuration key is missing."""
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
    """Read a configuration file and return its key-value pairs."""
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
    """Build and validate a configuration model from a file."""
    return ConfigModel.model_validate(build_config_dict(config_file))


def choices(colors: tuple[str, ...]) -> str:
    """Format the available colors as a numbered selection list."""
    result = ""
    for index, color in enumerate(colors):
        result += (f"{index} - {color}"
                   f"({colorize_string('██', *COLORS[color])})\n")
    result += "Choose a number: "
    return result


def choose_colors() -> tuple[str, str]:
    """Prompt the user to select wall and floor colors."""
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
