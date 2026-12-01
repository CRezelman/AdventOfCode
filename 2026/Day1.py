"""Day 1 Solve"""
import math

from utilities.solver import Solver
from collections import Counter

class Day1(Solver):

    def solve(self) -> None:
        counts = Counter(self.integers)
        most = counts.most_common(3)
        least = counts.most_common()[:-4:-1]
        self.part1 = math.prod([item[0] for item in most])
        self.part2 = math.prod([item[0] for item in least])

Day1(2026, 1).run()
