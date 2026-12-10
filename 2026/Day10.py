"""Day 10 Solve"""
from utilities.solver import Solver
from utilities.grid import Grid
from itertools import groupby

from collections import deque
from math import prod

class Day10(Solver):

    def shortest_path_length(self, grid: Grid, start: tuple[int, int]) -> int:
        q = deque([(start, 0)])
        visited = {start}

        directions = [(1,0), (-1,0), (0,1), (0,-1)]

        while q:
            (r, c), steps = q.popleft()

            if grid.grid[r][c] == "S":
                return steps

            for dr, dc in directions:
                nr, nc = r + dr, c + dc

                if (
                    0 <= nr < grid.rows 
                    and 0 <= nc <= grid.cols
                    and grid.grid[nr][nc] != '#' 
                    and (nr, nc) not in visited
                ):
                    visited.add((nr, nc))
                    q.append(((nr, nc), steps + 1))

        return -1

    def solve(self) -> None:
        self.grids = [Grid(grid) for grid in [list(group) for has_content, group in groupby(self.lines, bool) if has_content]]
        self.part1 = prod(sum(self.shortest_path_length(grid, start) for start in grid.find_in_grid_multiple('@')) for grid in self.grids)

    
Day10(2026, 10).run()
