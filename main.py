"""64-Maze Blitz solver: fewest steps from S to E per maze, or -1.

Reads one batch from /input/<id>.in (first line T; per maze a line "R C"
then R rows of C characters from ".#SE") and writes one answer per line to
/output/<id>.out.  An optional argv[1] input path (and argv[2] output path,
default stdout) overrides the /input//output convention for local testing.

Two exact breadth-first searches, picked per maze by open-cell fraction:

* Bit-parallel BFS (open mazes): the padded grid becomes one big int, one
  bit per cell.  A whole BFS layer is four shifts, three ORs and two ANDs
  in C, so a layer costs microseconds regardless of frontier size.  A layer
  cap (the break-even point against the cell search) falls back to the cell
  search, bounding the loss on a winding maze that happens to be open.
* Cell BFS (corridor mazes: perfect / serpentine / spiral, where the answer
  is thousands of layers but each frontier is a cell or two): flat padded
  grid, visited as a bytearray with walls and row breaks pre-marked, one
  list as the queue with a head index.  Neighbours are +-1 and +-W with no
  bounds or wall checks beyond the visited byte.

Padding: one wall row above and below; the newline at each row end is a
wall cell, so left/right steps off the grid land on a marked cell and the
rows never run together.
"""

import os
import sys

# translate tables: open cells (. S E) -> '1', everything else -> '0'
_T01 = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))
# visited pre-marking: walls (#) and row breaks (\n) -> 1, open -> 0
_TVIS = bytes(1 if i in (35, 10) else 0 for i in range(256))
# wall padding rows for every legal width (C + 1, C in 2..120)
_PADS = tuple(b"#" * w for w in range(122))


def _bit_bfs(g, w, s, e, cap):
    """Layer-parallel BFS on a big-int bitmask; None if cap layers pass."""
    avail = int(g.translate(_T01)[::-1], 2)
    f = 1 << s
    eb = 1 << e
    avail ^= f
    dist = 0
    while f:
        if f & eb:
            return dist
        if dist == cap:
            return None
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        avail ^= f
        dist += 1
    return -1


def _cell_bfs(g, w, s, e):
    """Queue BFS over the flat padded grid."""
    vis = bytearray(g.translate(_TVIS))
    vis[s] = 1
    q = [s]
    ap = q.append
    head = 0
    dist = 0
    while head < len(q):
        end = len(q)
        dist += 1
        while head < end:
            p = q[head]
            head += 1
            n = p - w
            if not vis[n]:
                if n == e:
                    return dist
                vis[n] = 1
                ap(n)
            n = p + w
            if not vis[n]:
                if n == e:
                    return dist
                vis[n] = 1
                ap(n)
            n = p - 1
            if not vis[n]:
                if n == e:
                    return dist
                vis[n] = 1
                ap(n)
            n = p + 1
            if not vis[n]:
                if n == e:
                    return dist
                vis[n] = 1
                ap(n)
    return -1


def solve(data):
    """Batch bytes -> answer bytes, one integer per line."""
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    ap = out.append
    for _ in range(t):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        r = int(data[pos:sp])
        c = int(data[sp + 1:nl])
        start = nl + 1
        size = r * (c + 1)
        grid = data[start:start + size]
        pos = start + size
        w = c + 1
        pad = _PADS[w]
        g = pad + grid + pad
        s = g.find(83)
        e = g.find(69)
        cells = r * c
        open_cells = cells - grid.count(35)
        ans = None
        if open_cells * 20 >= cells * 11:  # >=55% open: bit-parallel
            cap = open_cells * 1755 // (1350 + cells)
            ans = _bit_bfs(g, w, s, e, cap if cap > 64 else 64)
        if ans is None:  # corridor maze, or bit search hit its cap
            ans = _cell_bfs(g, w, s, e)
        ap(str(ans))
    return ("\n".join(out) + "\n").encode()


def main(argv):
    if len(argv) > 1:
        with open(argv[1], "rb") as fh:
            result = solve(fh.read())
        if len(argv) > 2:
            with open(argv[2], "wb") as fh:
                fh.write(result)
        else:
            sys.stdout.buffer.write(result)
        return
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        result = solve(fh.read())
    with open("/output/" + name[:-3] + ".out", "wb") as fh:
        fh.write(result)


if __name__ == "__main__":
    main(sys.argv)
