from .constants import DIRECTIONS


class Cell:
    """Define a 2D maze cell with its position and which walls are closed.

    Think about that as a square:
      ----
      |  |
      ----
    """
    def __init__(self, row: int, col: int) -> None:
        """Instantiate a new cell.

        Args:
            row: row-position of the cell (grows downwards).
            col: column-position of the cell (grows to the right).
        """
        self.row = row
        self.col = col
        self.north = True
        self.east = True
        self.south = True
        self.west = True
        self.visited = False
        self.is_42 = False
        self.parent: None | Cell = None
        self.in_path: bool = False

    def position(self) -> tuple[int, int]:
        """Return the (row, col) position of the cell."""
        return (self.row, self.col)

    def hex(self) -> str:
        """
        Return the hex digit that encodes the closed walls.

        Bits: north = 1, east = 2, south = 4, west = 8.
        """
        return hex(self.north + 2*self.east + 4*self.south + 8*self.west)[2:]

    def edit_wall_from_cell(
            self,
            direction: tuple[int, int],
            state: bool
            ) -> None:
        """Set the wall on the given side: True closes it, False opens it."""
        wall = next(w for w in DIRECTIONS.keys() if DIRECTIONS[w] == direction)
        setattr(self, wall, state)

    def mark_visited(self) -> None:
        """Mark the cell as visited."""
        self.visited = True

    def is_deadend(self) -> bool:
        """Return True if the cell has three or more closed walls."""
        return self.north + self.east + self.south + self.west > 2
