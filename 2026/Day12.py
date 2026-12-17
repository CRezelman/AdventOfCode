"""Day 12 Solve"""
from utilities.solver import Solver
from utilities.grid import Grid

from dataclasses import dataclass, field
from enum import Enum
from collections import deque
from itertools import groupby, count
from heapq import heappush, heappop


class CARDINALS(Enum):
    NORTH = "NORTH"
    SOUTH = "SOUTH"
    WEST = "WEST"
    EAST = "EAST"


@dataclass
class Room:
    id: str
    recursive: Grid
    mundane: Grid
    costs: dict[int, dict[CARDINALS, dict[CARDINALS, int | None]]] = field(
        default_factory=dict
    )


class Day12(Solver):

    RECURSION_DEPTH = 9

    DIRECTIONS = {
        CARDINALS.NORTH: (-1, 0),
        CARDINALS.SOUTH: (1, 0),
        CARDINALS.WEST: (0, -1),
        CARDINALS.EAST: (0, 1)
    }

    OPPOSITE = {
        CARDINALS.NORTH: CARDINALS.SOUTH,
        CARDINALS.SOUTH: CARDINALS.NORTH,
        CARDINALS.WEST: CARDINALS.EAST,
        CARDINALS.EAST: CARDINALS.WEST
    }

    def parse_rooms(self) -> list[Room]:
        room_blocks = [
            list(group)
            for is_header, group in groupby(
                self.lines,
                key=lambda l: l.startswith("Room ")
            )
            if not is_header
        ]

        headers = [line for line in self.lines if line.startswith("Room ")]

        rooms = []

        for header, block in zip(headers, room_blocks):
            room_id = header.split('"')[1]

            grids = [
                list(g)
                for is_empty, g in groupby(block, key=lambda l: l == "")
                if not is_empty
            ]

            rooms.append(
                Room(
                    id=room_id,
                    recursive=Grid(grids[0]),
                    mundane=Grid(grids[1])
                )
            )

        return rooms

    def get_entrance(
        self,
        grid: Grid,
        cardinal: CARDINALS
    ) -> tuple[int, int]:

        centre_row = grid.rows // 2
        centre_col = grid.cols // 2

        return {
            CARDINALS.NORTH: (0, centre_col),
            CARDINALS.SOUTH: (grid.rows - 1, centre_col),
            CARDINALS.WEST: (centre_row, 0),
            CARDINALS.EAST: (centre_row, grid.cols - 1)
        }[cardinal]

    def solve_bfs(
        self,
        grid: Grid,
        start: tuple[int, int],
        end: tuple[int, int]
    ) -> int | None:

        q = deque([(start, 0)])
        visited = {start}

        while q:
            (r, c), steps = q.popleft()

            if (r, c) == end:
                return steps

            for dr, dc in self.DIRECTIONS.values():
                nr, nc = r + dr, c + dc

                if (
                    0 <= nr < grid.rows
                    and 0 <= nc < grid.cols
                    and grid.grid[nr][nc] != '#'
                    and (nr, nc) not in visited
                ):
                    visited.add((nr, nc))
                    q.append(((nr, nc), steps + 1))

        return None

    def calculate_mundane_costs(self, room: Room) -> None:
        costs = {}

        for entrance in CARDINALS:
            costs[entrance] = {}

            for exit in CARDINALS:
                if entrance == exit:
                    costs[entrance][exit] = 0
                    continue

                costs[entrance][exit] = self.solve_bfs(
                    room.mundane,
                    self.get_entrance(room.mundane, entrance),
                    self.get_entrance(room.mundane, exit)
                )

        room.costs[0] = costs

    def calculate_recursive_costs(
        self,
        room: Room,
        depth: int
    ) -> None:

        recursive_grid = room.recursive
        child_depth = depth - 1

        costs = {}

        for start_side in CARDINALS:
            start = self.get_entrance(recursive_grid, start_side)

            distances = {}
            queue = []
            counter = count()

            start_node = (*start, start_side)

            distances[start_node] = 0
            heappush(
                queue,
                (0, next(counter), start_node)
            )

            exit_costs = {
                start_side: 0
            }

            while queue:
                distance, _, node = heappop(queue)

                if distance != distances[node]:
                    continue

                r, c, entry = node

                current_room_id = recursive_grid.grid[r][c]
                current_room = self.room_lookup[current_room_id]
                current_costs = current_room.costs[child_depth]

                # Check whether this node is one of the target entrances.
                for end_side in CARDINALS:
                    if end_side == start_side:
                        continue

                    if (r, c) != self.get_entrance(
                        recursive_grid,
                        end_side
                    ):
                        continue

                    internal_cost = current_costs[entry][end_side]

                    if internal_cost is not None:
                        total_cost = distance + internal_cost

                        if (
                            end_side not in exit_costs
                            or total_cost < exit_costs[end_side]
                        ):
                            exit_costs[end_side] = total_cost

                # Explore possible exits from the current child room.
                for exit_side in CARDINALS:
                    if exit_side == entry:
                        continue

                    internal_cost = current_costs[entry][exit_side]

                    if internal_cost is None:
                        continue

                    dr, dc = self.DIRECTIONS[exit_side]

                    nr = r + dr
                    nc = c + dc

                    if not (
                        0 <= nr < recursive_grid.rows
                        and 0 <= nc < recursive_grid.cols
                    ):
                        continue

                    next_entry = self.OPPOSITE[exit_side]
                    neighbour = (nr, nc, next_entry)

                    # Internal traversal followed by crossing into the next room.
                    new_distance = distance + internal_cost + 1

                    if new_distance < distances.get(
                        neighbour,
                        float("inf")
                    ):
                        distances[neighbour] = new_distance

                        heappush(
                            queue,
                            (new_distance, next(counter), neighbour)
                        )

            costs[start_side] = {
                exit_side: exit_costs.get(exit_side)
                for exit_side in CARDINALS
            }

        room.costs[depth] = costs

    def calculate_all_room_costs(self) -> None:

        for room in self.rooms:
            self.calculate_mundane_costs(room)

        for depth in range(1, self.RECURSION_DEPTH + 1):
            for room in self.rooms:
                self.calculate_recursive_costs(room, depth)

    def solve(self) -> None:
        self.rooms: list[Room] = self.parse_rooms()

        self.room_lookup: dict[str, Room] = {
            room.id: room for room in self.rooms
        }

        self.calculate_all_room_costs()

        self.part1 = self.room_lookup["T"].costs[
            self.RECURSION_DEPTH
        ][CARDINALS.WEST][CARDINALS.EAST]


Day12(2026, 12).run()
