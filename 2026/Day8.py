"""Day 8 Solve"""
from utilities.solver import Solver
from math import isqrt

class Day8(Solver):

    def get_character(self, seed: str, index: int) -> str:
        """
        ### Triangular number series\n
        `1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78, 91, 105, 120`\n
        `T_n = n(n+1)/2`\n
        \n
        #### Example: We want to find the 1348th character\n
        index = 1348\n
        ##### Remove the offset of the original seed's length\n
        q = 1348 - 8 = 1340\n
        ##### We solve the inequality to find which iteration of the series we are in\n
        k = 52\n
        T_52 ≤ 1340 < T_53\n
        T_52 = 52(51)/2 = 1326\n
        Therefore iteration  51 started appending characters at 8 + 1326 = 1334\n
        Its position in the newly appended section is:\n
        j = 1348-1334 = 14\n
        ##### Now we can map backwards to find which character this was mapped from\n
        index = 2(51) - 14 = 88\n
        \n
        We repeat this until our index has mapped back to the original seed.
        """
        seed_length = len(seed)

        while index >= seed_length:
            q = index - seed_length
            k = (isqrt(8 * q + 1) + 1) // 2
            j = q - k * (k - 1) // 2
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
