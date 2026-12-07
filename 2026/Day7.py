"""Day 7 Solve"""

import z3

from utilities.solver import Solver as BaseSolver


class Day7(BaseSolver):

    def parse_input(self):
        self.raw_instr: list[tuple] = []

        for line in self.lines:
            parts = line.split(" ")
            instr_id = parts[0]

            if 'from' in parts:
                dy, dx = map(int, parts[2].split(','))
                ref_id = parts[4]

                self.raw_instr.append(
                    ("reference", instr_id, ref_id, dy, dx)
                )

            elif 'between' in parts:
                id_one = parts[3]
                id_two = parts[5]

                self.raw_instr.append(
                    ("between", instr_id, id_one, id_two)
                )

            else:
                y, x = map(int, parts[3].split(','))

                self.raw_instr.append(
                    ("location", instr_id, y, x)
                )

    def build_solver(self):
        self.solver = z3.Solver()
        self.points: dict[str, tuple] = {}

        for instruction in self.raw_instr:
            operation = instruction[0]

            if operation == "location":
                _, node_id, y, x = instruction

                py, px = self.point(node_id)

                self.solver.add(
                    py == y,
                    px == x
                )

            elif operation == "reference":
                _, node_id, ref_id, dy, dx = instruction

                py, px = self.point(node_id)
                ry, rx = self.point(ref_id)

                self.solver.add(
                    py == ry + dy,
                    px == rx + dx
                )

            elif operation == "between":
                _, node_id, id_one, id_two = instruction

                py, px = self.point(node_id)
                y1, x1 = self.point(id_one)
                y2, x2 = self.point(id_two)

                self.solver.add(
                    2 * py == y1 + y2,
                    2 * px == x1 + x2
                )

    def point(self, node_id):
        if node_id not in self.points:
            self.points[node_id] = (
                z3.Real(f"{node_id}_y"),
                z3.Real(f"{node_id}_x")
            )

        return self.points[node_id]

    def get_coordinates(self, model, node_id):
        y, x = self.point(node_id)

        return (
            model.eval(y, model_completion=True),
            model.eval(x, model_completion=True)
        )

    def coord_lookup(self, node_id):
        y, x = self.point(node_id)

        self.solver.check()

        coordinates = self.get_coordinates(
            self.solver.model(),
            node_id
        )

        self.solver.push()

        self.solver.add(
            z3.Or(
                y != coordinates[0],
                x != coordinates[1]
            )
        )

        alternative = self.solver.check()

        if alternative == z3.sat:
            alternative_coordinates = self.get_coordinates(
                self.solver.model(),
                node_id
            )

            self.solver.pop()

            return {
                "unique": False,
                "solutions": [
                    coordinates,
                    alternative_coordinates
                ]
            }

        self.solver.pop()

        if alternative == z3.unsat:
            return coordinates

    def solve(self) -> None:
        self.parse_input()
        self.build_solver()

        self.part1 = self.coord_lookup('SHOVEL')
        self.part2 = self.coord_lookup('X')


Day7(2026, 7).run()
