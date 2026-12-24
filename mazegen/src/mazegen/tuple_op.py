"""
Operations on 2D coordinate tuples and Euclidean distance calculations.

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


def sum_tuples(
                p1: tuple[int, int],
                p2: tuple[int, int]
               ) -> tuple[int, int]:
    """Add two 2D coordinates.

    Args:
        p1: First coordinate.
        p2: Second coordinate.

    Returns:
        The component-wise sum.
    """
    return (p1[0] + p2[0], p1[1] + p2[1])


def subtract_tuples(
                    p1: tuple[int, int],
                    p2: tuple[int, int]
                    ) -> tuple[int, int]:
    """Subtract one 2D coordinate from another.

    Args:
        p1: Coordinate to subtract from.
        p2: Coordinate to subtract.

    Returns:
        The component-wise difference p1 - p2.
    """
    return (p1[0] - p2[0], p1[1] - p2[1])
