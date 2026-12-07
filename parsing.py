from render import colorize_string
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
from constants import COLORS, ICON_42


def icon_42_origin(
        height: PositiveInt,
        width: PositiveInt
        ) -> tuple[int, int]:
    """Return the position (row, column) of the top left corner of the 42 icon
    """
    return ((height - len(ICON_42)) // 2, (width - len(ICON_42[0])) // 2)


def is_in_42(
        row: NonNegativeInt,
        col: NonNegativeInt,
        height: PositiveInt,
        width: PositiveInt
        ) -> bool:
    row_origin, col_origin = icon_42_origin(height, width)
    row_icon = row - row_origin
    col_icon = col - col_origin
    return (
            0 <= row_icon < len(ICON_42)
            and 0 <= col_icon < len(ICON_42[0])
            and ICON_42[row_icon][col_icon] == "#"
    )


class ConfigModel(BaseModel):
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
        if isinstance(value, str):
            parts = value.split(",")
            if len(parts) != 2:
                raise ValueError(
                    f"Incorrect format of '{value}'" +
                    " it should be 'int,int' format"
                )
            x, y = int(parts[0]), int(parts[1])
            return (y, x) # stores as (row, col)
        return value

    ### PAGINA 8 do subject diz que entry deve ser diferente de exit
    ### E tambem considerei agora convencao do subject para x e y
    @model_validator(mode="after")
    def check_entry_exit(self) -> "ConfigModel":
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
    seen = set()
    for key in keys:
        if key in seen:
            return key
        else:
            seen.add(key)
    return None


def check_required_keys(config_dict: dict[str, str]) -> None:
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
