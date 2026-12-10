"""Day 10 Solve"""
from utilities.solver import Solver
from utilities.grid import Grid

from itertools import groupby, count
from heapq import heappush, heappop
from collections import deque
from math import prod

class Day10(Solver):
    DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def shortest_path_single(self, grid: Grid, start: tuple[int, int]) -> int:
        q = deque([(start, 0)])
        visited = {start}

        while q:
            (r, c), steps = q.popleft()

            if grid.grid[r][c] == "S":
                return steps

            for dr, dc in self.DIRECTIONS:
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


    def shortest_path_simultaneous(self, grid: Grid) -> int:
        rows, cols = grid.rows, grid.cols
        size = rows * cols

        starts = tuple(
            r * cols + c
            for r, c in grid.find_in_grid_multiple('@')
        )

        goals = {
            r * cols + c
            for r in range(rows)
            for c in range(cols)
            if grid.grid[r][c] == 'S'
        }

        # Precompute transitions.
        moves = [[0] * 4 for _ in range(size)]

        for r in range(rows):
            for c in range(cols):
                if grid.grid[r][c] == '#':
                    continue

                pos = r * cols + c

                for d, (dr, dc) in enumerate(self.DIRECTIONS):
                    nr, nc = r + dr, c + dc

                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid.grid[nr][nc] != '#'
                    ):
                        moves[pos][d] = nr * cols + nc
                    else:
                        moves[pos][d] = pos

        # Calculate individual distances to the nearest goal.
        distances = [-1] * size
        q = deque()

        for goal in goals:
            distances[goal] = 0
            q.append(goal)

        while q:
            pos = q.popleft()
            r, c = divmod(pos, cols)

            for dr, dc in self.DIRECTIONS:
                nr, nc = r + dr, c + dc

                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue

                if grid.grid[nr][nc] == '#':
                    continue

                neighbour = nr * cols + nc

                if distances[neighbour] == -1:
                    distances[neighbour] = distances[pos] + 1
                    q.append(neighbour)

        # Heuristic: maximum remaining individual distance.
        def heuristic(state):
            ds = [distances[pos] for pos in state]

            if any(d == -1 for d in ds):
                return float('inf')

            return max(ds)

        if all(pos in goals for pos in starts):
            return 0

        if heuristic(starts) == float('inf'):
            return -1

        # A* search.
        counter = count()
        initial_h = heuristic(starts)

        pq = [(initial_h, 0, next(counter), starts)]
        best = {starts: 0}

        while pq:
            _, steps, _, positions = heappop(pq)

            if steps != best[positions]:
                continue

            if all(pos in goals for pos in positions):
                return steps

            for d in range(4):
                next_state = tuple(
                    moves[pos][d]
                    for pos in positions
                )

                next_steps = steps + 1

                if next_steps >= best.get(next_state, float('inf')):
                    continue

                h = heuristic(next_state)

                if h == float('inf'):
                    continue

                best[next_state] = next_steps

                heappush(
                    pq,
                    (
                        next_steps + h,
                        next_steps,
                        next(counter),
                        next_state
                    )
                )

        return -1


    def solve(self) -> None:
        self.grids = [Grid(grid) for grid in [list(group) for has_content, group in groupby(self.lines, bool) if has_content]]
        self.part1 = prod(sum(self.shortest_path_single(grid, start) for start in grid.find_in_grid_multiple('@')) for grid in self.grids)
        self.part2 = prod(self.shortest_path_simultaneous(grid) for grid in self.grids)

    
Day10(2026, 10).run()

