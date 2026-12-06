from typing import Any


class DisjointSet:
    def __init__(self, items: list[Any]) -> None:
        """Initialize each element of items as its own representative"""
        self.parents = {x: x for x in items}

    """ 
    def find(self, x: Any) -> Any:
        root = x
        # x -> y -> z -><-
        # parente do x seria y no comeco ai testo y != x
        # root = y
        # self.parents[y] = z != y
        # root = z
        # self.parents[z] = z ai para 
        while self.parents[root] != root:
            root = self.parents[root]
        return root
    """

    """Micro otimizacao"""
    def find(self, x: Any) -> Any:
        """Return the representative of the set containing x."""
        root = x
        while self.parents[root] != root:
            root = self.parents[root]
        while x != root:
            parent = self.parents[x]
            self.parents[x] = root
            x = parent
        return root

    def union(self, x: Any, y: Any) -> None:
        """Merge the groups containing x and y."""
        x_rep = self.find(x)
        y_rep = self.find(y)
        self.parents[y_rep] = x_rep
