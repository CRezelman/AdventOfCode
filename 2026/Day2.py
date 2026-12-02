"""Day 2 Solve"""
from utilities.solver import Solver

class Day2(Solver):
    dist_map: dict[str, int] = {
        'r': 0,
        'o': 1,
        'y': 2,
        'g': 3,
        'b': 4,
        'v': 5
    }

    def calculate_distance(self, prev: str, curr: str) -> int:
        diff = abs(self.dist_map[curr] - self.dist_map[prev])
        if self.dist_map[curr] > self.dist_map[prev]:
            return diff
        else:
            return len(self.dist_map) - diff

    def count_inputs(self, line: str) -> dict[str, int]:
        self.counts = dict.fromkeys(self.dist_map.keys(), 0)
        for char in line:
            self.counts[char] += 1

    def solve_part1(self) -> None:
        self.prev_char = 'r'
        for char in self.line:
            self.part1 += self.calculate_distance(self.prev_char, char)
            self.prev_char = char

    def solve_part2(self) -> None:
        self.count_inputs(self.line)

        self.prev_char = 'r'
        for _ in enumerate(self.line):
            next_char = max(self.counts, key=lambda k: self.calculate_distance(self.prev_char, k) if self.counts[k] > 0 else -1)
            self.part2 += self.calculate_distance(self.prev_char, next_char)
            self.prev_char = next_char
            self.counts[next_char] -= 1
 

    def solve(self) -> None:
        self.solve_part1()
        self.solve_part2()

Day2(2026, 2).run()
