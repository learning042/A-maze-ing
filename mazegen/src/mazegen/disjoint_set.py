"""
Implement a disjoint-set data structure with path compression.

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

from typing import Any


class DisjointSet:
    """Represent a collection of disjoint sets using parent pointers."""

    def __init__(self, items: list[Any]) -> None:
        """Initialize each element as the representative of its own set.

        Args:
            items: Hashable elements to store.
        """
        self.parents = {x: x for x in items}

    def find(self, x: Any) -> Any:
        """Find the representative of an element's set, compressing the path.

        Args:
            x: Element to look up.

        Returns:
            The representative of the set that contains x.

        Raises:
            KeyError: If x is not in the structure.
        """
        root = x
        while self.parents[root] != root:
            root = self.parents[root]
        while x != root:
            parent = self.parents[x]
            self.parents[x] = root
            x = parent
        return root

    def union(self, x: Any, y: Any) -> None:
        """Merge the sets that contain two elements.

        Args:
            x: Element whose representative is kept.
            y: Element whose set is merged into that of x.

        Returns:
            None.

        Raises:
            KeyError: If x or y is not in the structure.
        """
        x_rep = self.find(x)
        y_rep = self.find(y)
        self.parents[y_rep] = x_rep
