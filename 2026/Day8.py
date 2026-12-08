"""Day 8 Solve"""
from utilities.solver import Solver
from math import isqrt

class Day8(Solver):

    def get_character(self, seed: str, index: int) -> str:
        seed_length = len(seed)

        while index >= seed_length:
            # Remove the original seed's contribution.
            q = index - seed_length

            # Find the triangular-number interval.
            k = (isqrt(8 * q + 1) + 1) // 2

            # Determine our position within the appended section.
            j = q - k * (k - 1) // 2

            # Map backwards through the reversed slice.
            index = 2 * (k - 1) - j

        return seed[index]


    def find_password(self, seed: str, start: int, length: int) -> str:
        return "".join(
            self.get_character(seed, i)
            for i in range(start - 1, start + length - 1)
        )


    def solve(self) -> None:
        seed, start, length = self.lines[0].split(" ")[-1], *map(int, (line.split(" ")[-1] for line in self.lines[1:3]))

        self.part1 = self.find_password(seed, start, length)
        self.part2 = self.find_password(seed, start + 100_000_000_000_000, length)
    
Day8(2026, 8).run()
