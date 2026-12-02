from render import colorize_string
from maze import COLORS
import readline  # noqa: F401
from pydantic import BaseModel, Field, ValidationError, PositiveInt, NonNegativeInt, model_validator, field_validator, ConfigDict
from typing import Literal, Any



class ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    WIDTH: PositiveInt 
    HEIGHT: PositiveInt
    ENTRY: tuple[NonNegativeInt, NonNegativeInt]
    EXIT: tuple[NonNegativeInt, NonNegativeInt]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: int = 42
    ALGORITHM: Literal["DFS", "KRUSKAL", "ALDOUS_BRODER"] = "DFS"
    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def tuple_check(cls, value: str) -> tuple[int, int]:
        converted = tuple(map(int, value.split(",")))
        if len(converted) != 2:
            raise ValueError(
                f"Incorrect format of '{value}'" +
                " it should be 'int,int' format"
            )
        return converted



def is_readable_line(line: str) -> bool:
    line = line.strip()
    if line == "":
        return False
    elif line.count("=") != 1:
        return False
    elif "=" in (line[0], line[-1]):
        return False
    elif line[0] == "#":
        return False
    return True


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
        buffer = [line for line in file.read().split("\n")
                  if is_readable_line(line)]
    keys = [key.split("=")[0] for key in buffer]
    values = [value.split("=")[1] for value in buffer]
    duplicate = find_duplicate(keys)
    if duplicate is not None:
        raise ValueError(f"Duplicated key {duplicate} in file '{config_file}'")
    config = {key: value for (key, value) in zip(keys, values)}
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
