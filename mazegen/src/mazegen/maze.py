from .cell import Cell
from .tuple_op import sum_tuples, subtract_tuples
from typing import Generator, IO, TextIO
import random
import sys
import time
from contextlib import nullcontext
from .render import render_maze
from .constants import NORTH, EAST, SOUTH, WEST, DIRECTIONS, COLORS, ICON_42


class Maze:
    """Defines the maze"""
    def __init__(self,
                 width: int,
                 height: int,
                 end: tuple[int, int],
                 start: tuple[int, int] = (0, 0),
                 wcolor: tuple[int, int, int] = COLORS["yellow"],
                 fcolor: tuple[int, int, int] = COLORS["blue"],
                 frame_duration: float = 0.001
                 ) -> None:
        """
        Instantiate a new maze.

        Args:
            width : width of the maze in cell-side unit
            height : height of the maze int cell-side unit
            end: where finishes solving the maze
            start: where start solving the maze
            grid : list of lists where each list has a cell object for each
                        line of the maze
            wcolor: Wall color
            fcolor: floor color
            frame_duration: Duration of each frame when
                        doing changes on the maze.

        """
        self.width = width
        self.height = height
        self.grid = [
                     [Cell(row, col) for col in range(width)]
                     for row in range(height)
                     ]
        self.end = end
        self.start = start
        self.wcolor = wcolor
        self.fcolor = fcolor
        self.frame_duration = frame_duration

    def show(
        self,
        attribute: str,
        filename: str | None = None,
        clear: bool = False,
        append: bool = False,
        solving_animation: bool = False
     ) -> None:

        from .solve_maze import solve_maze, get_path
        mode = "a" if append else "w"
        context: IO[str] | nullcontext[TextIO] = nullcontext(sys.stdout)
        if filename is not None:
            try:
                context = open(filename, mode)
            except OSError as e:
                print(e, file=sys.stderr)
                print(f"Error creating {filename}, exiting...",
                      file=sys.stderr)
                sys.exit(1)
        with context as f:
            if clear:
                f.seek(0)
                f.truncate()
            for row in self.grid:
                for cell in row:
                    value = getattr(cell, attribute)
                    if callable(value):
                        value = value()
                    print(value, file=f, end="")
                print(file=f)
            # troquei 1 por 0 e 0 por 1 para ficar igual o subject
            print(f"\n{self.start[1]},{self.start[0]}", file=f)
            print(f"{self.end[1]},{self.end[0]}", file=f)
            wcolor = self.wcolor
            fcolor = self.fcolor
            for _ in solve_maze(self):
                if solving_animation:
                    view = self.get_graphical_view()
                    print("\033[H" + render_maze(view, wcolor, fcolor))
                    time.sleep(self.frame_duration)
            print("\033[?25h\n")
            print(get_path(self), file=f)
            self.turn_all_cells_unvisited()

    def mark_visited(self, row: int, column: int) -> None:
        """Mark a cell in a certain row and column as visited"""
        cell = self.grid[row][column]
        cell.mark_visited()

    def return_available_neighbors(self, cell: Cell) -> list[Cell]:
        """
        Return the available (not visited and possible to visit)
        cells around the given cell.
        """
        position = cell.position()
        not_visited: list[Cell] = []
        for direction in (NORTH, EAST, SOUTH, WEST):
            cell_position = sum_tuples(position, direction)
            if cell_position[0] < 0 or cell_position[1] < 0:
                continue
            try:
                cell = self.grid[cell_position[0]][cell_position[1]]
            except IndexError:
                continue
            if not cell.visited and not cell.is_42:
                not_visited.append(cell)
        return not_visited

    def return_available_moves(self, cell: Cell) -> list[Cell]:
        position = cell.position()
        not_visited: list[Cell] = []
        for direction in (NORTH, EAST, SOUTH, WEST):
            cell_position = sum_tuples(position, direction)
            if cell_position[0] < 0 or cell_position[1] < 0:
                continue
            try:
                neighbor = self.grid[cell_position[0]][cell_position[1]]
            except IndexError:
                continue
            key = next(
                    k for k in DIRECTIONS.keys() if DIRECTIONS[k] == direction
                    )
            if (not neighbor.visited and
                    not neighbor.is_42 and
                    not getattr(cell, key)):
                not_visited.append(neighbor)
        return not_visited

    def get_cell(self, row: int, column: int) -> Cell:
        """Return a cell in a specific row and column"""
        return self.grid[row][column]

    def edit_wall(self, curr_cell: Cell, next_cell: Cell, state: bool) -> None:
        """Edit the wall,i.e., break or build it"""
        curr_pos = curr_cell.position()
        next_pos = next_cell.position()
        curr_cell.edit_wall_from_cell(
                                        subtract_tuples(next_pos, curr_pos),
                                        state
                                     )
        next_cell.edit_wall_from_cell(
                                        subtract_tuples(curr_pos, next_pos),
                                        state
                                     )

    def get_graphical_view(self) -> str:
        maze_representation = "██" + "█████" * self.width + "\n"
        start = self.get_cell(*self.start)
        end = self.get_cell(*self.end)
        for row in self.grid:
            row_raw = "██"
            for cell in row:
                position = cell.position()
                if cell.is_42:
                    row_raw += "###██"
                else:
                    if cell is start:
                        row_raw += "sss"
                    elif cell is end:
                        row_raw += "eee"
                    elif cell.in_path:
                        row_raw += "---"
                    elif cell.visited:
                        row_raw += "vvv"
                    else:
                        row_raw += "   "
                    if cell.east:
                        row_raw += "██"
                    elif (cell.in_path and
                          self.get_cell(position[0], position[1] + 1).in_path):
                        row_raw += "--"
                    elif (cell.visited and
                          self.get_cell(position[0], position[1] + 1).visited):
                        row_raw += "vv"
                    else:
                        row_raw += "  "
            maze_representation += row_raw + "\n"

            row_bottom = "██"
            for cell in row:
                if cell.south:
                    row_bottom += "█████"
                    continue
                position = cell.position()
                if (cell.in_path and
                    self.get_cell(position[0] + 1,
                                  position[1]).in_path):
                    row_bottom += "---"
                elif (cell.visited and
                      self.get_cell(position[0] + 1,
                                    position[1]).visited):
                    row_bottom += "vvv"
                else:
                    row_bottom += "   "
                if (cell.east or
                        cell.south or
                        self.get_cell(position[0] + 1, position[1]).east or
                        self.get_cell(position[0], position[1] + 1).south):
                    row_bottom += "██"
                elif (cell.visited and
                      self.get_cell(position[0] + 1, position[1]).visited
                      and
                      self.get_cell(position[0], position[1] + 1).visited
                      and
                      self.get_cell(position[0] + 1, position[1] + 1).visited):
                    row_bottom += "vv"
                else:
                    row_bottom += "  "

            maze_representation += row_bottom + "\n"
        return maze_representation

    def add_42icon(self) -> None:
        row_origin, col_origin = icon_42_origin(self.height, self.width)
        icon_width = len(ICON_42[0])
        icon_height = len(ICON_42)
        for row in range(icon_height):
            for column in range(icon_width):
                if ICON_42[row][column] == "#":
                    self.get_cell(
                            row + row_origin,
                            column + col_origin
                    ).is_42 = True

    def turn_all_cells_unvisited(self) -> None:
        """Mark all the cells of the maze as unvisited"""
        for row in self.grid:
            for cell in row:
                cell.visited = False

    def reset_path(self) -> None:
        """Removes the stored path in the maze."""
        for row in self.grid:
            for cell in row:
                cell.in_path = False

    # falar sobre isso
    def pacman(self, pacman_animation: bool = True) -> None:
        def fill_horizontal_holes(maze: Maze) -> Generator[None, None, None]:
            for i in range(maze.height):
                for j in range(maze.width):
                    hor = 0
                    try:
                        while (
                                not maze.get_cell(i, j + hor).east and
                                not maze.get_cell(i, j + hor).south and
                                not maze.get_cell(i + 1, j + hor).east and
                                not maze.get_cell(i, j + hor + 1).south
                              ):
                            hor += 1
                    except IndexError:
                        break
                    if hor > 1:
                        for k in range(1, hor):
                            maze.edit_wall(maze.get_cell(i, j + k),
                                           maze.get_cell(i + 1, j + k),
                                           True)
                            yield

        def fill_vertical_holes(maze: Maze) -> Generator[None, None, None]:
            for j in range(maze.width):
                for i in range(maze.height):
                    ver = 0
                    try:
                        while (not maze.get_cell(i + ver, j).east and
                               not maze.get_cell(i + ver, j).south and
                               not maze.get_cell(i + ver, j + 1).south and
                               not maze.get_cell(i + ver + 1, j).east):
                            ver += 1
                    except IndexError:
                        break
                    if ver > 1:
                        for k in range(1, ver):
                            self.edit_wall(maze.get_cell(i + k, j),
                                           maze.get_cell(i + k, j + 1),
                                           True)
                            yield

        grid = self.grid
        wcolor = self.wcolor
        fcolor = self.fcolor

        for row in grid:
            for curr_cell in row:
                if curr_cell.is_deadend() and not curr_cell.is_42:
                    try:
                        neighbors = self.get_deadend_pos(curr_cell)
                        next_cell = random.choice(neighbors)
                        self.edit_wall(curr_cell, next_cell, False)
                        if pacman_animation:
                            view = self.get_graphical_view()
                            print("\033[H" + render_maze(view, wcolor, fcolor))
                            time.sleep(self.frame_duration)
                    except (IndexError, StopIteration, KeyboardInterrupt):
                        continue
        for _ in fill_horizontal_holes(self):
            if pacman_animation:
                view = self.get_graphical_view()
                print("\033[H" + render_maze(view, wcolor, fcolor))
                try:
                    time.sleep(self.frame_duration)
                except KeyboardInterrupt:
                    pass
        for _ in fill_vertical_holes(self):
            if pacman_animation:
                view = self.get_graphical_view()
                print("\033[H" + render_maze(view, wcolor, fcolor))
                try:
                    time.sleep(self.frame_duration)
                except KeyboardInterrupt:
                    pass

    # dava para usar logo o metodo is_deadend
    def get_deadend_pos(self, cell: Cell) -> list[Cell]:
        position = cell.position()
        deadends: list[Cell] = []
        for direction in DIRECTIONS.keys():
            cell_position = sum_tuples(position, DIRECTIONS[direction])
            if cell_position[0] < 0 or cell_position[1] < 0:
                continue
            try:
                adj_cell = self.get_cell(*cell_position)
            except IndexError:
                continue
            if getattr(cell, direction) and not adj_cell.is_42:
                deadends.append(adj_cell)
        return deadends

    def get_walls(self) -> list[list[Cell]]:
        """
        Return a list of walls, i.e. a list of a list of cell and its neighbor
        """
        walls: list[list[Cell]] = []
        for row in self.grid:
            for cell in row:
                for neighbour in self.return_available_neighbors(cell):
                    if (cell.row < neighbour.row
                        or (cell.row == neighbour.row
                            and cell.col < neighbour.col)):
                        walls.append([cell, neighbour])
        return walls


def icon_42_origin(
        height: int,
        width: int
        ) -> tuple[int, int]:
    """Return the position (row, column) of the top left corner of the 42 icon
    """
    return ((height - len(ICON_42)) // 2, (width - len(ICON_42[0])) // 2)
