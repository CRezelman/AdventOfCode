
"""Day 9 Solve"""

from utilities.solver import Solver
from enum import Enum


class Day9(Solver):

    class Track(Enum):
        HORIZONTAL = '-', ((0, -1), (0, 1)), 3
        VERTICAL = '|', ((-1, 0), (1, 0)), 2
        BELOW_RIGHT = 'F', ((1, 0), (0, 1)), 5
        BELOW_LEFT = '7', ((1, 0), (0, -1)), 7
        ABOVE_RIGHT = 'L', ((-1, 0), (0, 1)), 11
        ABOVE_LEFT = 'J', ((-1, 0), (0, -1)), 13

    def validate_track(self, r: int, c: int, track: Track) -> bool:
        connections = track.value[1]

        for dr, dc in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
            nr, nc = r + dr, c + dc
            connects = (dr, dc) in connections

            # Check grid boundaries.
            if not (0 <= nr < self.grid.rows and 0 <= nc < self.grid.cols):
                if connects:
                    return False
                continue

            neighbour = self.grid.grid[nr][nc]

            # Blocked cells cannot contain connections.
            if neighbour == '#':
                if connects:
                    return False
                continue

            # Unknown cells do not impose constraints yet.
            if neighbour == '.':
                continue

            # Check whether the neighbour connects back.
            neighbour_track = next(
                (t for t in self.Track if t.value[0] == neighbour),
                None
            )

            if neighbour_track is None:
                return False

            opposite = (-dr, -dc)
            neighbour_connects = opposite in neighbour_track.value[1]

            if connects != neighbour_connects:
                return False

        return True

    def check_connections(self, r: int, c: int) -> bool:
        self.changed = False
        possibilities = [
            track for track in self.Track
            if self.validate_track(r, c, track)
        ]

        if len(possibilities) == 1:
            self.grid.grid[r][c] = possibilities[0].value[0]
            self.changed = True


    def calculate_score(self) -> None:
        for r in range(self.grid.rows):
            for c in range(self.grid.cols):
                value = self.grid.grid[r][c]

                track = next(
                    (t for t in self.Track if t.value[0] == value),
                    None
                )

                if track:
                    self.part1 += track.value[2] * ((r + 1) + (c * 1000))

    def solve(self) -> None:
        self.changed = True

        while self.changed:
            self.grid.search_grid('.', self.check_connections)

        self.calculate_score()


Day9(2026, 9).run()
