"""Day 7 Solve"""
from utilities.solver import Solver
from abc import ABC
from dataclasses import dataclass

@dataclass
class Instruction(ABC):
    id: str

@dataclass
class Location(Instruction):
    y: int
    x: int

@dataclass
class Reference(Instruction):
    ref_id: str
    dy: int
    dx: int

@dataclass
class Between(Instruction):
    id_one: str
    id_two: str


class Day7(Solver):

    def parse_input(self):
        self.raw_instr: list[Instruction] = []
        for line in self.lines:
            parts = line.split(" ")
            instr_id = parts[0]

            if 'from' in parts:
                ref_id = parts[4]
                dy, dx = parts[2].split(',')
                self.raw_instr.append(Reference(id=instr_id, ref_id=ref_id, dy=int(dy), dx=int(dx)))
            elif 'between' in parts:
                self.raw_instr.append(Between(id=instr_id, id_one=parts[3], id_two=parts[5]))
            else:
                y, x = parts[3].split(',')
                self.raw_instr.append(Location(id=instr_id, y=int(y), x=int(x)))

        self.instr_map: dict[str, Instruction] = {node.id: node for node in self.raw_instr}

    def coord_lookup(self, node_id, visiting=None):
        if node_id in self.memo:
            return self.memo[node_id]

        if visiting is None:
            visiting = set()

        node = self.instr_map.get(node_id)

        visiting.add(node_id)

        if isinstance(node, Location):
            result = (node.y, node.x)
        elif isinstance(node, Reference):
            ty, tx = self.coord_lookup(node.ref_id, visiting)
            result = (ty + node.dy, tx + node.dx)
        elif isinstance(node, Between):
            y1, x1 = self.coord_lookup(node.id_one, visiting)
            y2, x2 = self.coord_lookup(node.id_two, visiting)
            result = ((y1 + y2) // 2, (x1 + x2) // 2)

        visiting.remove(node_id)
        self.memo[node_id] = result
        return result

    def solve(self) -> None:
        self.parse_input()
        self.memo = {}
        self.part1 = self.coord_lookup('SHOVEL')
  
    
Day7(2026, 7).run()
