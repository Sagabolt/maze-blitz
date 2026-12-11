"""Exact shortest path in grid mazes, as fast as Python allows.

Reads a batch of mazes (T, then per maze "R C" and R rows of '.', '#',
'S', 'E') from the single file in /input and writes one answer per maze
to /output/<id>.out: the minimum number of 4-directional steps from S
to E, or -1 if unreachable. With no /input (local sample check) it
reads stdin and writes stdout instead.

Method: bit-parallel BFS. A maze becomes one big integer, one bit per
cell (the newline at each row end is a wall bit, so left/right shifts
can never wrap into the next row). One BFS level is a handful of
big-int shifts/ORs executed in C, expanding the whole frontier at
once. The one case that wastes work is a long narrow corridor, where
the frontier is a cell or two but the level count is huge; there the
solver switches to a plain cell BFS (cheaper per level when the
frontier is tiny) and switches back if the frontier widens again.
Both modes are exact BFS, so the answer is always the true optimum.
"""

import os
import sys

# Byte -> '0'/'1' for building the open-cell mask: '.', 'S', 'E' open.
_tbl = bytearray(b"0" * 256)
for _ch in b".SE":
    _tbl[_ch] = 49  # ord('1')
_OPEN = bytes(_tbl)
# Remaining-mask bits ('1' = unvisited open) -> blocked bytearray
# (1 = wall/visited, 0 = unvisited open).
_TO_BLOCKED = bytes.maketrans(b"01", b"\x01\x00")
# Blocked bytearray (0 open, 1 blocked, 2 exit) -> mask bits.
_TO_MASK = bytes.maketrans(b"\x00\x01\x02", b"101")


def solve(r, c, block):
    """Minimum steps S->E in one maze, or -1. block: R rows, LF-ended."""
    stride = c + 1
    n = len(block)
    s = block.find(b"S")
    e = block.find(b"E")
    if s < 0 or e < 0:
        return -1
    # Bit position of cell i is n-1-i (int() reads the first row as the
    # most significant bits); neighbours are +-1 and +-stride either way.
    remaining = int(block.translate(_OPEN), 2)
    front = 1 << (n - 1 - s)
    target = 1 << (n - 1 - e)
    remaining ^= front
    d = 0
    while front:
        front = ((front << 1) | (front >> 1)
                 | (front << stride) | (front >> stride)) & remaining
        d += 1
        if front & target:
            return d
        remaining ^= front
        if d & 31 == 0 and n > 2048 and front.bit_count() <= 2 \
                and remaining.bit_count() > 512:
            # Long narrow corridor: cell BFS is cheaper per level.
            ans = _cell_bfs(stride, n, e, front, remaining, d)
            if type(ans) is int:
                return ans
            # Frontier widened: resume bit-parallel BFS from its state.
            front, remaining, d = ans
    return -1


def _cell_bfs(stride, n, e, front, remaining, d):
    """Continue BFS cell by cell from a tiny frontier at distance d.

    Returns the answer (int), or the bit-BFS state (front, remaining, d)
    if the frontier widens enough that bit-parallel BFS wins again.
    """
    blocked = bytearray(b"\x01" * stride)
    blocked += format(remaining, "0%db" % n).encode().translate(_TO_BLOCKED)
    blocked += b"\x01" * stride
    blocked[e + stride] = 2
    q = []
    f = front
    while f:
        lsb = f & -f
        q.append(n - lsb.bit_length() + stride)
        f ^= lsb
    head = 0
    level_end = len(q)
    bl = blocked
    while head < len(q):
        if level_end - head >= 40:
            # Wide frontier: hand back to bit-parallel BFS.
            rem = int(bytes(bl[stride:stride + n]).translate(_TO_MASK), 2)
            front = 0
            for p in q[head:level_end]:
                front |= 1 << (n - 1 - (p - stride))
            return front, rem, d
        d += 1
        while head < level_end:
            p = q[head]
            head += 1
            np_ = p - 1
            v = bl[np_]
            if v == 0:
                bl[np_] = 1
                q.append(np_)
            elif v == 2:
                return d
            np_ = p + 1
            v = bl[np_]
            if v == 0:
                bl[np_] = 1
                q.append(np_)
            elif v == 2:
                return d
            np_ = p - stride
            v = bl[np_]
            if v == 0:
                bl[np_] = 1
                q.append(np_)
            elif v == 2:
                return d
            np_ = p + stride
            v = bl[np_]
            if v == 0:
                bl[np_] = 1
                q.append(np_)
            elif v == 2:
                return d
        level_end = len(q)
    return -1


def run(data):
    """Solve a whole batch; return the output text."""
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    for _ in range(t):
        nl = data.find(b"\n", pos)
        head = data[pos:nl].split()
        r = int(head[0])
        c = int(head[1])
        pos = nl + 1
        end = pos + r * (c + 1)
        out.append(str(solve(r, c, data[pos:end])))
        pos = end
    return "\n".join(out) + "\n"


def main():
    # Grading sandbox mounts /input and /output; the kit's local
    # process driver points MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR at
    # per-case directories instead.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = run(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
