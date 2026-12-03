"""Day 3 Solve"""
from itertools import combinations

from utilities.solver import Solver

class Day3(Solver):
    points: set[tuple[int, int]] = set()
    all_squares: set[tuple[tuple[int, int], ...]] = set()

    def solve(self) -> None:
        self.points = {
            (y, x)
            for y, line in enumerate(self.lines)
            for x, char in enumerate(line)
            if char == "#"
        }

        for (y1, x1), (y2, x2) in combinations(sorted(self.points), 2):
            dy = y2 - y1
            dx = x2 - x1

            if dy > 0 and dx == dy:
                if (y1, x2) in self.points and (y2, x1) in self.points:
                    self.part1 += 1

            for p3, p4 in (
                ((y1 - dx, x1 + dy), (y2 - dx, x2 + dy)),
                ((y1 + dx, x1 - dy), (y2 + dx, x2 - dy)),
            ):
                if p3 in self.points and p4 in self.points:
                    self.all_squares.add(frozenset(((y1, x1), (y2, x2), p3, p4)))

        self.part2 = len(self.all_squares)

    
Day3(2026, 3).run()
