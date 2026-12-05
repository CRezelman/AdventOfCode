"""Day 5 Solve"""
import re

from utilities.solver import Solver
from collections import deque


def append(current: str, value: str) -> str:
    return value if current == '0' else current + value


def backspace(current: str) -> str:
    return current[:-1] if len(current) > 1 else '0'


def octal(current: str) -> str:
    return oct(int(current))[2:]


def replace(current: str, old: str, new: str) -> str:
    return current.replace(old, new)


def divide(current: str, divisor: str) -> str:
    return str(int(current) // int(divisor))


def multiply(current: str, multiplier: str) -> str:
    return str(int(current) * int(multiplier))


def press(current: str, button: str) -> str:
    if button == 'bksp':
        return backspace(current)

    if button == 'oct':
        return octal(current)

    if '->' in button:
        old, new = button.split('->')
        return replace(current, old, new)

    if button.startswith('/'):
        return divide(current, button[1:])

    if button.startswith('*'):
        return multiply(current, button[1:])

    return append(current, button)


def safe_press(current: str, button: str, limit: int | None = None) -> str:
    result = press(current, button)

    if limit is not None and int(result) > limit:
        return current

    return result


def find_values(
    buttons: list[str],
    max_presses: int | None = None,
    limit: int | None = None
) -> set[str]:
    visited = {'0'}
    queue = deque([('0', 0)])
    results = set()

    while queue:
        value, depth = queue.popleft()

        if max_presses is not None and depth >= max_presses:
            continue

        for button in buttons:
            result = safe_press(value, button, limit)

            results.add(result)

            if result not in visited:
                visited.add(result)
                queue.append((result, depth + 1))

    return results


class Day5(Solver):

    def solve(self) -> None:
        buttons = re.findall(r'\[(.*?)\]', self.line)

        part1_values = find_values(buttons, max_presses=3)
        part2_values = find_values(buttons, limit=9999)

        self.part1 += sum(map(int, part1_values))
        self.part2 += sum(map(int, part2_values))


Day5(2026, 5).run()
