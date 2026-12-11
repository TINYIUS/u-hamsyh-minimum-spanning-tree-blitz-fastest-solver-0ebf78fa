"""Minimum spanning tree solver (Kruskal) for the make.fun MST Blitz bounty.

Reads the graph from /input/<id>.in (the only file in /input) and writes the
total weight of a minimum spanning tree, or -1 when the graph is not
connected, to /output/<id>.out.  Pure Python 3.13 stdlib, no network.

Speed notes (scoring is fastest, caps ~1.05-1.28 s per hidden test):
  * Parse with map(int, data.split()) -- C-level tokenising + conversion --
    then build (weight, u, v) tuples with C-level slicing/zip, and sort the
    tuples (comparison on weight first, all in C).
  * Union-find with iterative path halving and union by size, inlined in the
    Kruskal loop (no per-edge function calls).
  * Two cheap exits before parsing the whole file: n == 1 -> 0, and
    m < n - 1 -> -1 (a connected graph needs at least n - 1 edges).
  * All arithmetic is exact Python int (weights < 2**62, totals can exceed
    2**63); no floats anywhere.
"""

import os

IN_DIR = os.environ.get("MST_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MST_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(IN_DIR)
    name = None
    for nm in names:
        if nm.endswith(".in"):
            name = nm
            break
    if name is None:
        name = names[0]
    with open(os.path.join(IN_DIR, name), "rb") as f:
        data = f.read()

    # Header only: split stops after the first two numbers.
    head = data.split(None, 2)
    n = int(head[0])
    m = int(head[1])

    if n == 1:
        ans = "0"
    elif m < n - 1:
        ans = "-1"
    else:
        nums = list(map(int, data.split()))
        # nums = [n, m, u0, v0, w0, u1, v1, w1, ...]
        edges = list(zip(nums[4::3], nums[2::3], nums[3::3]))
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for wt, u, v in edges:
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += wt
                taken += 1
                if taken == need:
                    break
        ans = str(total) if taken == need else "-1"

    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, stem + ".out"), "w") as f:
        f.write(ans)
        f.write("\n")


main()
