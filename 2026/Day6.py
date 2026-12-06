"""Day 6 Solve"""
from utilities.solver import Solver
import networkx as nx
from collections import deque

def graph_to_yx_coords(G: nx.Graph):
    corners = [node for node, deg in G.degree() if deg == 2]

    origin = corners[0]
    down_nbr, right_nbr = list(G.neighbors(origin))

    coords = {
        origin: (0, 0),
        down_nbr: (1, 0),
        right_nbr: (0, 1),
    }

    queue = deque([down_nbr, right_nbr])

    while queue:
        curr = queue.popleft()
        cy, cx = coords[curr]

        for nxt in G.neighbors(curr):
            if nxt in coords:
                continue

            other_placed = [n for n in G.neighbors(nxt) if n in coords and n != curr]

            if other_placed:
                pn = other_placed[0]
                py, px = coords[pn]
                shared_corner = next(
                    iter(set(G.neighbors(curr)) & set(G.neighbors(pn)) & coords.keys())
                )
                ky, kx = coords[shared_corner]
                coords[nxt] = (cy + py - ky, cx + px - kx)
            else:
                prev = next(n for n in G.neighbors(curr) if n in coords)
                py, px = coords[prev]
                coords[nxt] = (cy + (cy - py), cx + (cx - px))

            queue.append(nxt)

    return coords


def align_coordinates(coords, anchors):
    symmetries = [
        lambda y, x: (y, x),     # Identity
        lambda y, x: (-x, y),    # Rotate 90°
        lambda y, x: (-y, -x),   # Rotate 180°
        lambda y, x: (x, -y),    # Rotate 270°
        lambda y, x: (y, -x),    # Flip horizontal
        lambda y, x: (-y, x),    # Flip vertical
        lambda y, x: (x, y),     # Transpose (main diagonal)
        lambda y, x: (-x, -y),   # Anti-transpose (anti-diagonal)
    ]

    anchor_items = list(anchors.items())
    ref_id, (ref_ty, ref_tx) = anchor_items[0]
    ref_sy, ref_sx = coords[ref_id]

    for transform in symmetries:
        ty0, tx0 = transform(ref_sy, ref_sx)
        dy = ref_ty - ty0
        dx = ref_tx - tx0

        all_match = True
        for node_id, (target_y, target_x) in anchor_items[1:]:
            sy, sx = coords[node_id]
            ty, tx = transform(sy, sx)
            if (ty + dy, tx + dx) != (target_y, target_x):
                all_match = False
                break

        if all_match:
            aligned = {}
            for node_id, (sy, sx) in coords.items():
                ty, tx = transform(sy, sx)
                aligned[node_id] = (ty + dy, tx + dx)
            return aligned


class Day6(Solver):

    def solve(self) -> None:
        G = nx.Graph()
        for line in self.lines:
            origin, destinations = line.split('-')
            destinations = destinations.split(',')

            for dest in destinations:
                G.add_edge(int(origin), int(dest))


        self.part1 = nx.center(G)[0]

        coord_map = graph_to_yx_coords(G)

        target_anchors = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }

        final_coords = align_coordinates(coord_map, target_anchors)
        self.part2 = final_coords[2026]
    
Day6(2026, 6).run()
