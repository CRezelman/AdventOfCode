"""Day 4 Solve"""
from utilities.solver import Solver

class Day4(Solver):

    def min_repeating(self, barcode: str) -> int:
        n = len(barcode)

        for k in range(1, n + 1):
            for offset in range(k):
                chars = set(barcode[offset::k]) - {'?'}

                if len(chars) > 1:
                    break
            else:
                return k

        return n

    def solve(self) -> None:
        for line in self.lines:
            self.part1 += self.min_repeating(line)

        self.part2 = self.min_repeating(self.line.replace("\n", ""))

Day4(2026, 4).run()
