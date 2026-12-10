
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

    class DisjointSet:

        def __init__(self, items):
            self.parent = {item: item for item in items}
            self.size = {item: 1 for item in items}

        def find(self, item):
            if self.parent[item] != item:
                self.parent[item] = self.find(self.parent[item])

            return self.parent[item]

        def union(self, a, b) -> bool:
            a, b = self.find(a), self.find(b)

            if a == b:
                return False

            if self.size[a] < self.size[b]:
                a, b = b, a

            self.parent[b] = a
            self.size[a] += self.size[b]

            return True

        def connected(self, a, b) -> bool:
            return self.find(a) == self.find(b)

        def component_size(self, item) -> int:
            return self.size[self.find(item)]

    DIRECTIONS = (
        (-1, 0),
        (0, 1),
        (1, 0),
        (0, -1)
    )

    def solve(self) -> None:
        self.track_map = {
            track.value[0]: track for track in self.Track
        }

        # Part 1: Resolve logically determinable tracks.
        self.changed = True

        while self.changed:
            self.changed = False
            self.grid.search_grid('.', self.check_connections)

        self.part1 = self.calculate_score()

        # Part 2: Resolve the remaining tracks.
        self.initialise_components()

        self.changed = True

        while self.changed:
            self.changed = False

            for r in range(self.grid.rows):
                for c in range(self.grid.cols):
                    if self.grid.grid[r][c] != '.':
                        continue

                    possibilities = [
                        track for track in self.Track
                        if self.validate_track(r, c, track)
                        and self.can_add_track(r, c, track)
                    ]

                    if len(possibilities) == 1:
                        track = possibilities[0]

                        self.grid.grid[r][c] = track.value[0]
                        self.add_track(r, c, track)

                        self.changed = True

        # Ensure the entire grid has been resolved.
        unresolved = sum(
            value == '.'
            for row in self.grid.grid
            for value in row
        )

        if unresolved:
            raise ValueError(f"Could not resolve {unresolved} cells")

        # Verify that everything belongs to one component.
        roots = {
            self.dsu.find(cell)
            for cell in self.cells
        }

        if len(roots) != 1:
            raise ValueError("Grid contains disconnected components")

        self.part2 = self.calculate_score()


    def validate_track(self, r: int, c: int, track: Track) -> bool:
        connections = track.value[1]

        for dr, dc in self.DIRECTIONS:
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
            neighbour_track = self.track_map.get(neighbour)

            if neighbour_track is None:
                return False

            opposite = (-dr, -dc)
            neighbour_connects = opposite in neighbour_track.value[1]

            if connects != neighbour_connects:
                return False

        return True

    def check_connections(self, r: int, c: int) -> None:
        possibilities = [
            track for track in self.Track
            if self.validate_track(r, c, track)
        ]

        if len(possibilities) == 1:
            self.grid.grid[r][c] = possibilities[0].value[0]
            self.changed = True


    @staticmethod
    def edge(a, b):
        return frozenset((a, b))

    def initialise_components(self) -> None:
        self.cells = [
            (r, c)
            for r in range(self.grid.rows)
            for c in range(self.grid.cols)
            if self.grid.grid[r][c] != '#'
        ]

        self.total_cells = len(self.cells)
        self.dsu = self.DisjointSet(self.cells)

        # Keep track of connections already represented in Union-Find.
        self.confirmed_edges = set()

        # Add connections from all existing tracks.
        for r, c in self.cells:
            char = self.grid.grid[r][c]

            if char == '.':
                continue

            track = self.track_map[char]

            if not self.validate_track(r, c, track):
                raise ValueError(f"Invalid existing track at {(r, c)}")

            for dr, dc in track.value[1]:
                nr, nc = r + dr, c + dc

                edge = self.edge((r, c), (nr, nc))

                if edge in self.confirmed_edges:
                    continue

                self.confirmed_edges.add(edge)

                if not self.dsu.union((r, c), (nr, nc)):
                    if self.dsu.component_size((r, c)) < self.total_cells:
                        raise ValueError("Existing tracks contain a smaller loop")

    def can_add_track(self, r: int, c: int, track: Track) -> bool:
        """
        Determine whether adding this track would create
        a closed loop excluding other cells.

        Simulates the two unions locally without modifying
        the actual DisjointSet.
        """

        # Temporary Union-Find state for the candidate's edges.
        parent = {}
        sizes = {}

        def find(cell):
            root = self.dsu.find(cell)

            while root in parent:
                root = parent[root]

            return root

        def component_size(root):
            return sizes.get(root, self.dsu.size[root])

        for dr, dc in track.value[1]:
            neighbour = (r + dr, c + dc)
            edge = self.edge((r, c), neighbour)

            # This connection is already represented.
            if edge in self.confirmed_edges:
                continue

            a = find((r, c))
            b = find(neighbour)

            size_a = component_size(a)
            size_b = component_size(b)

            if a == b:
                # A cycle is only valid if it contains every cell.
                if size_a < self.total_cells:
                    return False

            else:
                # Simulate union by size.
                if size_a < size_b:
                    a, b = b, a
                    size_a, size_b = size_b, size_a

                parent[b] = a
                sizes[a] = size_a + size_b

        return True

    def add_track(self, r: int, c: int, track: Track) -> None:
        """Commit a track and merge its connections."""

        for dr, dc in track.value[1]:
            neighbour = (r + dr, c + dc)
            edge = self.edge((r, c), neighbour)

            if edge in self.confirmed_edges:
                continue

            self.confirmed_edges.add(edge)

            if not self.dsu.union((r, c), neighbour):
                if self.dsu.component_size((r, c)) < self.total_cells:
                    raise ValueError("Unexpected smaller loop")


    def calculate_score(self) -> int:
        score_map = {
            track.value[0]: track.value[2]
            for track in self.Track
        }

        return sum(
            score_map.get(value, 0) * ((r + 1) + (c * 1000))
            for r, row in enumerate(self.grid.grid)
            for c, value in enumerate(row)
        )


Day9(2026, 9).run()
