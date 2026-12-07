"""Main entry point for maze generation and interactive visualization."""

from mazegen import (
                     MazeGenerator,
                     DFSGenerator,
                     KruskalGenerator,
                     AldousBroderGenerator,
                     Maze,
                     render_maze,
                     COLORS
)
from parsing import ConfigModel, build_config, choose_colors
import os
import subprocess
import sys
import time
import readline  # noqa: F401


MAZE_ALGORITHMS: dict[str,
                      type[DFSGenerator] |
                      type[KruskalGenerator] |
                      type[AldousBroderGenerator]] = {
                    "DFS": DFSGenerator,
                    "KRUSKAL": KruskalGenerator,
                    "ALDOUS_BRODER": AldousBroderGenerator
}


def make_maze_from_config(
            config: ConfigModel,
            gen: MazeGenerator,
            wcolor: tuple[int, int, int] = COLORS["yellow"],
            fcolor: tuple[int, int, int] = COLORS["blue"]
            ) -> Maze | None:
    """Generate a maze using the provided configuration and generator."""
    try:
        maze = gen.creator(
                            width=config.WIDTH,
                            height=config.HEIGHT,
                            end=config.EXIT,
                            start=config.ENTRY,
                            wcolor=wcolor,
                            fcolor=fcolor,
                            has_42=config.HAS_42,
                            frame_duration=config.FRAME_DURATION,
                            is_perfect=config.PERFECT,
                            seed=config.SEED
                            )
        return maze
    except KeyboardInterrupt:
        print("\nCanceled maze creation", file=sys.stderr)
        _exiting(1)
    except Exception as error:
        print(error, file=sys.stderr)
        _exiting(1)
    return None


def _exiting(status: int, sleep_time: float = 1) -> None:
    """Display an exit message, restore the terminal, and terminate."""
    try:
        print("\nExiting", end="")
        for _ in range(3):
            print(".", end="", flush=True)
            time.sleep(sleep_time)
        print()
    finally:
        subprocess.run(["cls" if os.name == "nt" else "clear"])
        print("\033[?25h\n")
        sys.exit(status)


def main() -> None:
    """Load the configuration and run the interactive maze application."""
    if len(sys.argv) != 2:
        print("Usage: python a_maze_ing.py config.txt", file=sys.stderr)
        sys.exit(1)
    try:
        config = build_config(sys.argv[1])
    except ValueError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    except (OSError, UnicodeDecodeError):
        print(f"Error opening {sys.argv[1]}, exiting...", file=sys.stderr)
        sys.exit(1)
    gen = MAZE_ALGORITHMS[config.ALGORITHM]()
    maze = make_maze_from_config(config, gen)
    if maze is None:
        sys.exit(1)
    try:
        maze.show("hex", config.OUTPUT_FILE, solving_animation=True)
    except KeyboardInterrupt:
        _exiting(1)
    done = False
    show_path = True
    while not done:
        subprocess.run(["cls" if os.name == "nt" else "clear"])
        view = maze.get_graphical_view()
        print(render_maze(view, maze.wcolor, maze.fcolor, show_path))
        print("=== A-Maze-ing ===")
        choice = 0
        while (choice not in range(1, 5)):
            try:
                choice = int(input(
                    "1. Re-generate a new maze\n"
                    "2. Show / Hide the shortest path\n"
                    "3. Change the maze colours\n"
                    "4. Quit\n"
                    "Choice? (1-4): "
                ))
            except ValueError:
                print("Please insert a valid number", file=sys.stderr)
                continue
            except (KeyboardInterrupt, EOFError):
                print()
                choice = 4
            finally:
                print("\033[0J")
        match choice:
            case 1:
                maze = make_maze_from_config(
                    config, gen, maze.wcolor, maze.fcolor)
                if maze is None:
                    print("Maze generation failed, exiting...",
                          file=sys.stderr)
                    sys.exit(1)
                try:
                    maze.show("hex", config.OUTPUT_FILE,
                              solving_animation=True)
                except KeyboardInterrupt:
                    _exiting(1)
            case 2:
                show_path = not show_path
            case 3:
                try:
                    color_wall, color_floor = choose_colors()
                    maze.wcolor = COLORS[color_wall]
                    maze.fcolor = COLORS[color_floor]
                except (KeyboardInterrupt, EOFError):
                    pass
                except KeyError as error:
                    print(f"Invalid key: {error}", file=sys.stderr)
                except (ValueError, IndexError):
                    print("Invalid option\nGoing back to menu...",
                          file=sys.stderr)
                    try:
                        time.sleep(3)
                    except KeyboardInterrupt:
                        pass
            case 4:
                print("\nexiting...")
                done = True
            case _:
                print("Invalid choice. Try again...", file=sys.stderr)


if __name__ == "__main__":
    main()
