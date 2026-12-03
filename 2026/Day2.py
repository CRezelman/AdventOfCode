"""Day 2 Solve"""
from collections import Counter

from utilities.solver import Solver

class Day2(Solver):
    DIST_MAP: dict[str, int] = {
        'r': 0,
        'o': 1,
        'y': 2,
        'g': 3,
        'b': 4,
        'v': 5
    }

    def calculate_distance(self, prev_instr: str, instr: str) -> int:
        size = len(self.DIST_MAP)
        distance = (self.DIST_MAP[instr] - self.DIST_MAP[prev_instr]) % size
        return distance if distance > 0 else size

    def solve(self) -> None:
        prev_p1 = 'r'
        prev_p2 = 'r'
        counts = Counter(self.line)

        for instr in self.line:
            self.part1 += self.calculate_distance(prev_p1, instr)
            prev_p1 = instr

            next_instr = max(counts, key=lambda k: self.calculate_distance(prev_p2, k) if counts[k] > 0 else -1)
            self.part2 += self.calculate_distance(prev_p2, next_instr)
            prev_p2 = next_instr
            counts[next_instr] -= 1

Day2(2026, 2).run()
