"""Day 4 Solve"""
from utilities.solver import Solver

class Day4(Solver):

    def smallest_repeating_unit(self, s: str) -> int:
        n = len(s)

        for k in range(1, n + 1):
            for offset in range(k):
                chars = set(s[offset::k]) - {'?'}

                if len(chars) > 1:
                    break
            else:
                return k

        return n

    def solve(self) -> None:
        for line in self.lines:
            self.part1 += self.smallest_repeating_unit(line)

        self.part2 = self.smallest_repeating_unit(self.line.replace("\n", ""))

Day4(2026, 4).run()
