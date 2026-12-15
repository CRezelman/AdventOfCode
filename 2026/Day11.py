"""Day 11 Solve"""
from utilities.solver import Solver
import ast


class Day11(Solver):

    def solve_part1(self, item_number: int) -> int:
        namespace = {"acc": item_number}

        for line in self.lines:
            if " if " in line:
                line += " else acc"
            exec(line, {}, namespace)

        return namespace["acc"]

    def solve_part2(self, item_number: int) -> int:
        possible_values = [(item_number, item_number)]

        for line in reversed(self.lines):
            possible_values = self.reverse_step(possible_values, line)

        return sum(hi - lo + 1 for lo, hi in possible_values)

    @staticmethod
    def normalise(intervals):
        if not intervals:
            return []

        intervals = sorted(
            intervals,
            key=lambda interval: float("-inf") if interval[0] is None else interval[0]
        )

        merged = [intervals[0]]

        for lo, hi in intervals[1:]:
            prev_lo, prev_hi = merged[-1]

            if prev_hi is None or lo is None or lo <= prev_hi + 1:
                merged[-1] = (
                    prev_lo,
                    None if prev_hi is None or hi is None else max(prev_hi, hi)
                )
            else:
                merged.append((lo, hi))

        return merged

    @staticmethod
    def intersect(first, second):
        result = []

        for lo1, hi1 in first:
            for lo2, hi2 in second:
                lo = lo1 if lo2 is None else lo2 if lo1 is None else max(lo1, lo2)
                hi = hi1 if hi2 is None else hi2 if hi1 is None else min(hi1, hi2)

                if lo is None or hi is None or lo <= hi:
                    result.append((lo, hi))

        return Day11.normalise(result)

    @staticmethod
    def contains(intervals, value):
        return any(
            (lo is None or lo <= value) and (hi is None or value <= hi)
            for lo, hi in intervals
        )

    @staticmethod
    def shift(intervals, amount):
        return [
            (
                None if lo is None else lo + amount,
                None if hi is None else hi + amount
            )
            for lo, hi in intervals
        ]

    def parse_expression(self, expression):
        node = ast.parse(expression, mode="eval").body
        return self.get_affine(node)

    def get_affine(self, node):
        if isinstance(node, ast.Name) and node.id == "acc":
            return 1, 0

        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return 0, node.value

        if isinstance(node, ast.UnaryOp):
            a, b = self.get_affine(node.operand)

            if isinstance(node.op, ast.USub):
                return -a, -b

            if isinstance(node.op, ast.UAdd):
                return a, b

        if isinstance(node, ast.BinOp):
            a1, b1 = self.get_affine(node.left)
            a2, b2 = self.get_affine(node.right)

            if isinstance(node.op, ast.Add):
                return a1 + a2, b1 + b2

            if isinstance(node.op, ast.Sub):
                return a1 - a2, b1 - b2

        raise ValueError(f"Unsupported expression: {ast.dump(node)}")

    def parse_instruction(self, line):
        _, rhs = line.split("=", 1)

        if " if " in rhs:
            expression, condition = rhs.split(" if ", 1)
            return self.parse_expression(expression.strip()), self.parse_condition(condition.strip())

        return self.parse_expression(rhs.strip()), None

    @staticmethod
    def parse_condition(condition):
        node = ast.parse(condition, mode="eval").body

        if (
            not isinstance(node, ast.Compare)
            or not isinstance(node.left, ast.Name)
            or node.left.id != "acc"
            or len(node.ops) != 1
            or len(node.comparators) != 1
        ):
            raise ValueError(f"Unsupported condition: {condition}")

        value_node = node.comparators[0]

        if isinstance(value_node, ast.Constant):
            value = value_node.value
        elif (
            isinstance(value_node, ast.UnaryOp)
            and isinstance(value_node.op, ast.USub)
            and isinstance(value_node.operand, ast.Constant)
        ):
            value = -value_node.operand.value
        else:
            raise ValueError(f"Expected integer comparison: {condition}")

        if not isinstance(value, int):
            raise ValueError(f"Expected integer comparison: {condition}")

        operators = {
            ast.Gt: ">",
            ast.GtE: ">=",
            ast.Lt: "<",
            ast.LtE: "<=",
            ast.Eq: "==",
            ast.NotEq: "!="
        }

        operator = operators.get(type(node.ops[0]))

        if operator is None:
            raise ValueError(f"Unsupported comparison: {condition}")

        return operator, value

    @staticmethod
    def condition_intervals(condition, result=True):
        if condition is None:
            return [(None, None)] if result else []

        operator, value = condition

        intervals = {
            ">": [(value + 1, None)],
            ">=": [(value, None)],
            "<": [(None, value - 1)],
            "<=": [(None, value)],
            "==": [(value, value)],
            "!=": [(None, value - 1), (value + 1, None)]
        }

        inverse = {
            ">": "<=",
            ">=": "<",
            "<": ">=",
            "<=": ">",
            "==": "!=",
            "!=": "=="
        }

        if not result:
            operator = inverse[operator]

        return intervals[operator]

    def reverse_step(self, current_values, line):
        (a, b), condition = self.parse_instruction(line)

        # Reverse the executed branch.
        if a == 1:
            executed = self.shift(current_values, -b)
        elif a == -1:
            executed = [
                (
                    None if hi is None else b - hi,
                    None if lo is None else b - lo
                )
                for lo, hi in current_values
            ]
        elif a == 0:
            executed = [(None, None)] if self.contains(current_values, b) else []
        else:
            raise ValueError(f"Unsupported inverse expression: {a} * acc + {b}")

        if condition is not None:
            executed = self.intersect(
                executed,
                self.condition_intervals(condition)
            )

        # Reverse the skipped branch.
        skipped = []

        if condition is not None:
            skipped = self.intersect(
                current_values,
                self.condition_intervals(condition, result=False)
            )

        return self.normalise(executed + skipped)

    def solve(self) -> None:
        self.part1 = self.solve_part1(2026)
        self.part2 = self.solve_part2(2026)


Day11(2026, 11).run()
