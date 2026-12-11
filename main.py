"""Minimum spanning tree weight, solved as fast as pure Python allows.

The program runs once per test case.  It reads the single graph file
mounted under /input (the only file there), computes the exact total
weight of a minimum spanning tree -- or -1 when the graph is not
connected -- and writes that one integer to the matching file under
/output.  Standard input is closed and standard output is not read, so
nothing here prints the answer; the file write is the whole result.

Algorithm: Kruskal's algorithm, with every stage pushed into C loops
or trimmed to the fewest Python operations that still stay exact.

Parsing.  The whole file is read as bytes, split on whitespace, and
converted with map(int, ...), so tokenising and decimal conversion
both run in C.  Three strided slices then pull the flat number list
apart into endpoint columns u, v and the weight column w, again in C.
Weights stay Python ints end to end, never floats, so values up to
2^62 - 1 and totals past 2^63 are exact.

Ordering.  Instead of building a tuple per edge and sorting tuples,
the edge indices are sorted with the weight column's own __getitem__
as the key: sorted(range(m), key=ws.__getitem__).  The key function
is a C method, comparisons are plain integer compares, and no
per-edge tuple is ever allocated.  In local benchmarks this beat
(weight, u, v) tuples, packed single-integer edges, byte-string
weights, and heap-based partial selection -- the last because these
graphs usually force Kruskal to examine nearly every edge anyway
(a disconnected graph, or one vertex whose edges are all heavy,
leaves nothing to save by selecting only the lightest few).

Small weights.  When the file is short per edge (under 16 bytes a
line, which bounds how many digits the weights can have) and the
largest weight turns out to be at most 64, a counting sort by weight
replaces the comparison sort: one pass appending each index to its
weight's bucket, then concatenation.  Graphs whose weights are all
1, 2 or 3 order in linear time this way.  The length check keeps the
max() scan off the common path, where it would be pure overhead.

Union-find sweep.  One pass over the ordered indices with an inlined
disjoint-set structure: path halving on find, union by size, no
function calls per edge.  A cheap pre-check rejects many cycle edges
before either find runs: if parent[u] == parent[v] the endpoints
already share a parent node (or u == v, a loop), so they are in the
same tree.  That one comparison also disposes of loops, which need
no separate filtering, and multi-edges fall out naturally -- the
cheapest copy joining two components is taken, later copies form
cycles.  The sweep stops the moment n - 1 edges are taken; if the
edges run out first, some vertex is unreachable and the answer is
-1.  A single vertex needs no edges and answers 0.

Exit.  After the output file is written and closed, the program
leaves through os._exit(0) instead of returning through interpreter
shutdown.  With hundreds of thousands of int objects alive, normal
teardown spends real CPU time freeing them; the answer is already
safely on disk, so that work buys nothing.  Locally this saved
several milliseconds per large test.

Only the standard library is used -- in fact only os.listdir and
os._exit beside built-ins -- keeping import and start-up cost, which
every timed run pays, as small as possible.
"""

from os import listdir, _exit


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        answer = 0
    else:
        # Flat layout: n, m, then u0 v0 w0 u1 v1 w1 ...  Strided
        # slices separate the three columns in C.
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]

        # Order edge indices by weight.  Short lines mean short
        # weights, so try the linear counting sort there; the max()
        # scan is skipped entirely on ordinary inputs.
        if m and len(data) < 16 * m:
            top = max(ws)
            if top <= 64:
                buckets = [[] for _ in range(top + 1)]
                for i, w in enumerate(ws):
                    buckets[w].append(i)
                order = [i for bucket in buckets for i in bucket]
            else:
                order = sorted(range(m), key=ws.__getitem__)
        else:
            order = sorted(range(m), key=ws.__getitem__)

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        answer = -1

        for i in order:
            u = us[i]
            v = vs[i]
            # Same parent node => already one tree (loops included).
            if parent[u] == parent[v]:
                continue
            # Find u's root, halving the path as we climb.
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            # Find v's root the same way.
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru == rv:
                continue
            # Union by size: smaller tree under the larger root.
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                answer = total
                break

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as fh:
        fh.write(str(answer) + "\n")
    # Answer is written and the file closed; skip interpreter
    # teardown, which would only free the graph's int objects.
    _exit(0)


main()
