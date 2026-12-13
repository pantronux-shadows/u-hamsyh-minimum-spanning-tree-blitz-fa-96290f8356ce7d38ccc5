# Minimum Spanning Tree Blitz - fastest solver entry.
# Reads the single case file from the input mount, writes one line: the MST
# total weight, or -1 when the graph is not connected.
#
# The grader runs "python3 -P -s /bot/main.py" once per case, so this file is
# self-contained: the mounts reach the program as environment variables
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR), falling back to /input and /output.
#
# Algorithm: Kruskal over edges packed into single integers, so the sort works
# on plain ints at C speed and the union loop decodes endpoints with shifts:
#     packed = (weight << 48) | (u << 24) | v
# which orders by weight first, exactly Kruskal's order. Weights reach 2**62-1,
# so a packed edge is a 111-bit Python int; that still sorts and shifts far
# faster than tuples of three ints. Vertices fit 24 bits (n <= 50000).
#
# Parsing streams three int() maps through zip, so no intermediate tuple list
# is built. The find is iterative path splitting with union by size, so the
# long chain test never touches the recursion limit and stays near O(m alpha).
# Self-loops cost one find comparison each and never enter the tree. The loop
# stops the moment n-1 tree edges are accepted, so the dense test never walks
# its remaining 60k+ heavier edges. Fewer than n-1 accepts after the last edge
# means the graph is disconnected: -1. Sums are Python ints, so an answer past
# 2**63 prints exactly.

import os


def solve(data):
    if len(data) < 4:
        # only possible header here is "1 0": a single vertex is connected
        return 0
    it = map(int, data.split())
    n = next(it)
    m = next(it)
    packed = [(w << 48) | (u << 24) | v for u, v, w in zip(it, it, it)]
    packed.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    used = 0
    need = n - 1
    for e in packed:
        u = (e >> 24) & 0xFFFFFF
        v = e & 0xFFFFFF
        # find with path splitting: point each node at its grandparent
        p = parent[u]
        while p != u:
            g = parent[p]
            parent[u] = g
            u = g
            p = parent[u]
        p = parent[v]
        while p != v:
            g = parent[p]
            parent[v] = g
            v = g
            p = parent[v]
        if u == v:
            continue
        if size[u] < size[v]:
            u, v = v, u
        parent[v] = u
        size[u] += size[v]
        total += e >> 48
        used += 1
        if used == need:
            break
    if used == need:
        return total
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    case = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            case = name[:-3]
            break
    with open(os.path.join(in_dir, case + ".in"), "rb") as f:
        data = f.read()
    answer = solve(data)
    with open(os.path.join(out_dir, case + ".out"), "w") as f:
        f.write(str(answer) + "\n")


main()
