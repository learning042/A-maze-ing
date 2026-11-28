from render import colorize_string
from maze import COLORS
import readline  # noqa: F401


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


def parse_config(config: dict[str, str]
                 ) -> dict[str, str | bool | int | tuple[int, int]]:
    built_config: dict[str, str | bool | int | tuple[int, int]] = {}
    for key in config.keys():
        if key == "OUTPUT_FILE":
            built_config[key] = config[key]
        elif key == "ALGORITHM":
            algorithms = ("DFS", "KRUSKAL", "ALDOUS_BRODER")
            if config[key] not in algorithms:
                raise ValueError(
                    f"ALGORITHM should be one of the following {algorithms}")
            else:
                built_config[key] = config[key]
        elif key == "PERFECT":
            if config[key].lower() not in ("true", "false"):
                raise ValueError("PERFECT should be either 'True' or 'False'")
            else:
                built_config[key] = config[key].lower() == "true"
        elif key in ("WIDTH", "HEIGHT", "SEED"):
            built_config[key] = int(config[key])
            if int(config[key]) <= 0:
                raise ValueError(f"'{key}' must be positive")
        elif key in ("ENTRY", "EXIT"):
            value = tuple(map(int, config[key].split(",")))
            if len(value) != 2:
                raise ValueError(
                    f"Incorrect format of '{key}'" +
                    " it should be 'int,int' format"
                )
            built_config[key] = value
        else:
            raise ValueError(f"Invalid key: '{key}' in file 'config.txt'.")

    return built_config


def check_required_keys(config: dict[str, str]) -> None:
    REQUIRED_KEYS = [
                     "WIDTH",
                     "HEIGHT",
                     "ENTRY",
                     "EXIT",
                     "OUTPUT_FILE",
                     "PERFECT"
    ]
    missing = tuple(key for key in REQUIRED_KEYS if key not in config)
    if missing:
        raise ValueError(f"Missing {', '.join(missing)} in config file")


def build_config_dict(config_file: str
                      ) -> dict[str, str | bool | int | tuple[int, int]]:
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
    return parse_config(config)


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
