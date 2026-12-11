# Minimum Spanning Tree Blitz — fast exact solver

A single-file Python program that reads one undirected weighted graph
from the file mounted under `/input` and writes the exact total weight
of its minimum spanning tree to `/output` — or `-1` when the graph is
not connected. Weights run up to 2^62 − 1 and the answer can pass
2^63, so everything is computed with exact Python integers, never
floats.

The solver is Kruskal's algorithm tuned for constant factors: the
input is parsed in bulk with `map(int, data.split())`, the three
columns are separated with strided slices, and edge indices are
ordered by sorting with the weight column's `__getitem__` as key, so
no per-edge tuple is ever built. When every weight is tiny (checked
only on short-line inputs, where that is possible), a linear counting
sort by weight replaces the comparison sort. The union-find sweep is
inlined with path halving, union by size, and a same-parent pre-check
that rejects cycle edges and loops before either find runs. After the
answer file is closed the program exits via `os._exit(0)`, skipping
interpreter teardown over hundreds of thousands of int objects.

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Buruhcrypto777/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Buruhcrypto777/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

New to make.fun? Join with my referral link: https://make.fun/r/1dmvtzwc

Locally (CPython 3.12 on a shared VM, end-to-end including interpreter
start, best of five runs) the practice case of 17,600 vertices and
50,600 edges finishes in about 95 ms, and synthetic graphs shaped
like the hidden suite — a dense 390-vertex graph, 27,720 vertices
with weights only 1/2/3, a 49,800-vertex chain, a star, disconnected
graphs, loops with repeated edges near 2^53, and zero/giant mixes —
land between roughly 97 and 120 ms each; a maximal random graph of
50,000 vertices and 100,000 edges takes about 198 ms.  Variants that
were benchmarked and rejected include tuple edges, packed-integer
edges, byte-string weights, float keys (inexact past 2^53, and slower
to parse), heap-based partial selection, and array-backed union-find
arrays.
