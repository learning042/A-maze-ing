from render import colorize_string
from maze import COLORS
import readline  # noqa: F401
from pydantic import BaseModel, Field, ValidationError, PositiveInt, NonNegativeInt, model_validator, field_validator, ConfigDict
from typing import Literal, Any
import sys




def is_in_42(
        row: NonNegativeInt,
        col: NonNegativeInt,
        height: PositiveInt,
        width: PositiveInt
    ) -> bool:
    icon = (
            "#   ###",
            "#     #",
            "### ###",
            "  # #  ",
            "  # ###",
    )
    row_icon = row - (height - len(icon)) // 2
    col_icon = col - (width - len(icon[0])) // 2
    return (
            0 <= row_icon < len(icon)
            and 0 <= col_icon < len(icon[0])
            and icon[row_icon][col_icon] == "#"
    )


class ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    WIDTH: PositiveInt 
    HEIGHT: PositiveInt
    ENTRY: tuple[NonNegativeInt, NonNegativeInt]
    EXIT: tuple[NonNegativeInt, NonNegativeInt]
    OUTPUT_FILE: str
    PERFECT: bool = False
    SEED: int = 42
    ALGORITHM: Literal["DFS", "KRUSKAL", "ALDOUS_BRODER"] = "DFS"
    HAS_42: bool = True

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def parse_coord(cls, value: str) -> tuple[int, int]:
        if isinstance(value, str):
            converted = tuple(int(num) for num in value.split(","))
            if len(converted) != 2:
                raise ValueError(
                    f"Incorrect format of '{value}'" +
                    " it should be 'int,int' format"
                )
            return converted
        return value

    @model_validator(mode="after")
    def check_entry_exit(self) -> "ConfigModel":
        if self.HAS_42:
            if is_in_42(*self.ENTRY, self.HEIGHT, self.WIDTH):
                raise ValueError("'ENTRY' must not be in the 42 icon")
            if is_in_42(*self.EXIT, self.HEIGHT, self.WIDTH):
                raise ValueError("'EXIT' must not be in the 42 icon")
        return self

                

def is_readable_line(line: str) -> bool:
    line = line.strip()
    is_comment = line.startswith("#")
    if (
            not is_comment
            and (line.count("=") > 1
            or line.startswith("=")
            or line.endswith("="))
        ):
        print(f"Invalid line in config file: '{line}'", file=sys.stderr)
        sys.exit(1)
    return bool(line) and not is_comment


# talvez trocar isso para dar uma lista de duplicatas
def find_duplicate(keys: list[str]) -> str | None:
    seen = set()
    for key in keys:
        if key in seen:
            return key
        else:
            seen.add(key)
    return None


def check_required_keys(config):
    REQUIRED_KEYS = (
            "WIDTH",
            "HEIGHT",
            "ENTRY",
            "EXIT",
            "OUTPUT_FILE",
            "PERFECT"
    ) 
    missing = tuple(key for key in REQUIRED_KEYS if key not in config)
    if missing:
        raise ValueError(f"Missing {', '.join(missing)} in config file")
        

def build_config_dict(config_file: str) -> dict[str, str]: 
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
    return ConfigModel.model_validate(build_config_dict(config_file))


def choices(colors: tuple[str, ...]) -> str:
    result = ""
    for index, color in enumerate(colors):
        result += (f"{index} - {color}"
                   f"({colorize_string('██', *COLORS[color])})\n")
    result += "Choose a number: "
    return result


def choose_colors() -> tuple[str, str]:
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
    # match ou deixar assim
    color_floor = colors[int(input(
                    "Select floor color\n"
                    f"{input_display}"
                    ).strip().lower())
    ]

    return (color_wall, color_floor)


if __name__ == "__main__":
    config = build_config("config.txt")
    for attr in config.__dict__:
        print(getattr(config, attr))
