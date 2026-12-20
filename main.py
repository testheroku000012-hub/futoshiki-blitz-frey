"""Futoshiki Blitz solver.

Bitmask domains with queue-driven propagation: a settled cell leaves its
row and column, every inequality pushes both bounds through empty cells,
chain bounds from the inequality graph trim the opening domains, hidden
singles are folded out of each unit with two bitmask accumulators, and
search branches on the smallest remaining domain.
"""

import os
import sys

_TABLES = {}


def tables(n):
    """Per-size peer lists, units and bound masks, built once."""
    t = _TABLES.get(n)
    if t is not None:
        return t
    nn = n * n
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        ps = [r * n + k for k in range(n) if k != c]
        ps += [k * n + c for k in range(n) if k != r]
        peers.append(ps)
    units = [[r * n + k for k in range(n)] for r in range(n)]
    units += [[k * n + c for k in range(n)] for c in range(n)]
    full = (1 << (n + 1)) - 2  # bits 1..n
    below = [0] * (n + 2)  # below[v]: values strictly under v
    above = [0] * (n + 2)  # above[v]: values strictly over v
    above[0] = full
    for v in range(1, n + 2):
        below[v] = (1 << v) - 2 if v > 1 else 0
        above[v] = full & ~((1 << (v + 1)) - 2)
    size = 1 << (n + 1)
    pop = [d.bit_count() for d in range(size)]
    lowv = [(d & -d).bit_length() - 1 if d else 0 for d in range(size)]
    highv = [d.bit_length() - 1 for d in range(size)]
    t = (peers, units, full, below, above, pop, lowv, highv)
    _TABLES[n] = t
    return t


def chain_bounds(n, less, greater):
    """Longest inequality chains by relaxing every edge to a fixed point.

    lo[i] is the length of the longest chain ending at i, so the cell
    value is at least lo[i]; hi[i] is the longest chain starting at i,
    so the value is at most n - hi[i] + 1.
    """
    nn = n * n
    lo = [1] * nn
    hi = [1] * nn
    edges = [(a, b) for a in range(nn) for b in less[a]]
    changed = True
    while changed:
        changed = False
        for a, b in edges:  # a < b
            if lo[b] <= lo[a]:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] <= hi[b]:
                hi[a] = hi[b] + 1
                changed = True
    return lo, hi


def solve_one(n, givens, ineq):
    peers, units, full, below, above, pop, lowv, highv = tables(n)
    nn = n * n
    less = [[] for _ in range(nn)]     # less[i]: cells that must exceed i
    greater = [[] for _ in range(nn)]  # greater[i]: cells that must stay under i
    for a, b in ineq:  # a < b
        less[a].append(b)
        greater[b].append(a)
    lo, hi = chain_bounds(n, less, greater)
    dom = [0] * nn
    for i in range(nn):
        g = givens[i]
        if g:
            dom[i] = 1 << g
        else:
            # values lo[i] .. n - hi[i] + 1 survive the chains
            dom[i] = full & above[lo[i] - 1] & below[n - hi[i] + 2]

    def propagate(dom, stack):
        """Queue propagation plus hidden singles; False on contradiction."""
        queued = bytearray(nn)
        for i in stack:
            queued[i] = 1
        push = stack.append
        while True:
            while stack:
                i = stack.pop()
                queued[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:  # settled: leaves row and column
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd ^ d
                            if not nd:
                                return False
                            dom[p] = nd
                            if not queued[p]:
                                queued[p] = 1
                                push(p)
                low_i = lowv[d]
                high_i = highv[d]
                for j in less[i]:  # i < j
                    jd = dom[j]
                    nd = jd & above[low_i]
                    if nd != jd:
                        if not nd:
                            return False
                        dom[j] = nd
                        jd = nd
                        if not queued[j]:
                            queued[j] = 1
                            push(j)
                    nd = dom[i] & below[highv[jd]]
                    if nd != dom[i]:
                        if not nd:
                            return False
                        dom[i] = nd
                        if not queued[i]:
                            queued[i] = 1
                            push(i)
                for j in greater[i]:  # j < i
                    jd = dom[j]
                    nd = jd & below[high_i]
                    if nd != jd:
                        if not nd:
                            return False
                        dom[j] = nd
                        jd = nd
                        if not queued[j]:
                            queued[j] = 1
                            push(j)
                    nd = dom[i] & above[lowv[jd]]
                    if nd != dom[i]:
                        if not nd:
                            return False
                        dom[i] = nd
                        if not queued[i]:
                            queued[i] = 1
                            push(i)
            # Hidden singles: fold each unit into once/twice masks.
            found = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                hidden = once & ~twice
                if hidden:
                    for i in unit:
                        h = dom[i] & hidden
                        if h and h != dom[i]:
                            if h & (h - 1):
                                return False  # one cell, two sole values
                            dom[i] = h
                            if not queued[i]:
                                queued[i] = 1
                                push(i)
                            found = True
            if not found:
                return True

    def search(dom):
        # Branch on the smallest open domain, most constrained first.
        best = -1
        best_size = n + 1
        best_deg = -1
        for i in range(nn):
            d = dom[i]
            if d & (d - 1):
                size = pop[d]
                if size <= best_size:
                    deg = len(less[i]) + len(greater[i])
                    if size < best_size or deg > best_deg:
                        best = i
                        best_size = size
                        best_deg = deg
                        if size == 2 and deg >= 4:
                            break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    if not propagate(dom, list(range(nn))):
        return None
    solved = search(dom)
    return [highv[d] for d in solved]

def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    names = []
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            answer = run(fh.read())
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write(answer)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
