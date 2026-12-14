"""64-Maze Blitz: fastest exact shortest-path solver.

Two exact breadth-first searches, chosen per maze by how the search
actually unfolds:

* Bit-parallel BFS (the default).  Each maze is packed into one Python
  big integer, one bit per cell, with the newline at the end of every
  row kept as a wall bit.  That extra wall column stops a step left
  from column 0 (or right from the last column) wrapping onto the row
  above or below, so the whole frontier expands with four shifts
  masked against the cells not visited yet.  Every operation in the
  loop runs in C on ~30-bit digits, so a distance layer costs a
  handful of big-int ops instead of one Python step per cell.  This
  wins whenever the frontier is wide: open grids, caves, rooms,
  random walls.

* Per-cell BFS (the corridor escape).  In serpentine, spiral and
  perfect mazes the frontier stays a few cells wide for thousands of
  layers, and big-int ops over the whole grid stop paying.  So if the
  frontier is still tiny after 16 layers in a corridor-density maze
  (under 52% open cells: perfect/serpentine/spiral territory), or
  after 160 layers in any maze, the search converts its remaining
  bitmask to a bytearray grid and finishes cell by cell over a flat
  queue, padded with wall rows so neighbour checks need no bounds
  tests.  The conversion is exact: the queue starts from precisely
  the current frontier at precisely the current distance.

Parsing uses C primitives only: bytes.find for the headers and the
S/E positions, bytes.translate to turn the grid into '0'/'1' digits,
int(..., 2) to pack those digits into the bitmask, and int.bit_count
for the open-cell density.

Reads the only file in /input and writes the matching .out file in
/output, as the grader requires.  With no /input directory it falls
back to stdin/stdout so the public sample check works too.
"""

import os
import sys

# '.' 'S' 'E' are open (1); '#' and the row-ending newline are walls (0).
_TABLE = bytes.maketrans(b".SE#\n", b"11100")
# Remaining-bitmask digits back to grid bytes for the per-cell phase.
_BIN2CELL = bytes.maketrans(b"01", b"\x00\x01")


def solve(data):
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    append = out.append
    table = _TABLE
    bin2cell = _BIN2CELL
    for _ in range(t):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        rows = int(data[pos:sp])
        width = int(data[sp + 1:nl]) + 1  # +1 for the newline wall column
        pos = nl + 1
        size = rows * width
        seg = data[pos:pos + size]
        pos += size

        frontier = 1 << (size - 1 - seg.find(83))       # 'S'
        goal_pos = seg.find(69)                         # 'E'
        goal = 1 << (size - 1 - goal_pos)
        remaining = int(seg.translate(table), 2) ^ frontier

        # Corridor-density mazes get an early chance to switch to the
        # per-cell search; every maze gets a late one.  Both switches
        # also require a tiny frontier, so a search that is about to
        # open up stays bit-parallel.
        cells = rows * (width - 1)
        switch_at = 16 if (remaining.bit_count() + 1) * 100 < cells * 52 else 160

        dist = 0
        ans = -1
        w = width
        while frontier:
            frontier = ((frontier << 1) | (frontier >> 1)
                        | (frontier << w) | (frontier >> w)) & remaining
            dist += 1
            if frontier & goal:
                ans = dist
                break
            remaining ^= frontier
            if dist == switch_at and frontier.bit_count() <= 24:
                # Finish cell by cell from this exact frontier.
                grid = bytearray(w)
                grid += f"{remaining:0{size}b}".encode().translate(bin2cell)
                grid += bytes(w)
                queue = []
                f = frontier
                while f:
                    lsb = f & -f
                    queue.append(size - lsb.bit_length() + w)
                    f ^= lsb
                grid[goal_pos + w] = 2
                head = 0
                qappend = queue.append
                while head < len(queue):
                    dist += 1
                    end = len(queue)
                    while head < end:
                        cur = queue[head]
                        head += 1
                        n = cur + 1
                        v = grid[n]
                        if v:
                            if v == 2:
                                ans = dist
                                head = end = len(queue)
                                break
                            grid[n] = 0
                            qappend(n)
                        n = cur - 1
                        v = grid[n]
                        if v:
                            if v == 2:
                                ans = dist
                                head = end = len(queue)
                                break
                            grid[n] = 0
                            qappend(n)
                        n = cur + w
                        v = grid[n]
                        if v:
                            if v == 2:
                                ans = dist
                                head = end = len(queue)
                                break
                            grid[n] = 0
                            qappend(n)
                        n = cur - w
                        v = grid[n]
                        if v:
                            if v == 2:
                                ans = dist
                                head = end = len(queue)
                                break
                            grid[n] = 0
                            qappend(n)
                    if ans >= 0:
                        break
                break
        append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        try:
            fh = open("/output/" + out_name, "wb")
        except OSError:
            os.makedirs("/output", exist_ok=True)
            fh = open("/output/" + out_name, "wb")
        with fh:
            fh.write(solve(data))
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
