"""Implement a disjoint-set data structure with path compression."""

from typing import Any


class DisjointSet:
    """Represent a collection of disjoint sets using parent pointers."""

    def __init__(self, items: list[Any]) -> None:
        """Initialize each element as its own set representative."""
        self.parents = {x: x for x in items}

    def find(self, x: Any) -> Any:
        """Return the representative of x's set using path compression."""
        root = x
        while self.parents[root] != root:
            root = self.parents[root]
        while x != root:
            parent = self.parents[x]
            self.parents[x] = root
            x = parent
        return root

    def union(self, x: Any, y: Any) -> None:
        """Merge the sets containing x and y."""
        x_rep = self.find(x)
        y_rep = self.find(y)
        self.parents[y_rep] = x_rep
