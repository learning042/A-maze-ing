"""
Expose the public classes, functions, and constants of the mazegen package.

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

from .cell import Cell
from .maze_gen import (MazeGenerator,
                       DFSGenerator,
                       KruskalGenerator,
                       AldousBroderGenerator
                       )
from .maze import Maze, icon_42_origin
from .render import render_maze, colorize_string
from .constants import COLORS, ICON_42
from .disjoint_set import DisjointSet
from .solve_maze import get_path, solve_maze
from .tuple_op import subtract_tuples, sum_tuples

__all__ = ["Cell",
           "MazeGenerator",
           "DFSGenerator",
           "KruskalGenerator",
           "AldousBroderGenerator",
           "Maze",
           "icon_42_origin",
           "render_maze",
           "colorize_string",
           "COLORS",
           "ICON_42",
           "DisjointSet",
           "get_path",
           "solve_maze",
           "subtract_tuples",
           "sum_tuples"]
