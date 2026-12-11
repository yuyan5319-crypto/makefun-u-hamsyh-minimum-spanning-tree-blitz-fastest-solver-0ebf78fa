# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/yuyan5319-crypto/makefun-u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/yuyan5319-crypto/makefun-u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning tree weight for one undirected weighted graph
(up to 50,000 vertices and 100,000 edges, weights below 2^62), or -1 when
the graph is disconnected. Built for speed: every entry that passes the
hidden tests is timed, and the least CPU time wins.

## How it works

- **Parsing dominates**, so the fixed input format (plain decimal integers
  separated by single spaces and newlines) is translated byte-wise into a
  JSON array and parsed by the standard library's C scanner (`_json`, the
  scanner behind `json.loads`, minus `json`'s import cost), with a
  `split`/`int` fallback. Weights stay exact Python ints end to end — the
  answer can pass 2^63 and is never routed through a float.
- **No edge tuples.** The three columns are sliced out of the flat integer
  list and only an index list is sorted, keyed by the weight column, so
  the sort moves small ints while comparing weights in C.
- **Kruskal** with union by size and path halving, stopping the moment the
  tree is complete. Loops and repeated edges need no special handling:
  a loop's ends always share a root, and equal weights are interchangeable.
- **Dense graphs** (`m > 10n`) take a shortcut: `heapq.nsmallest` picks a
  small prefix of the weight order; if that prefix already connects the
  graph, its Kruskal tree is the full graph's tree (Kruskal on the whole
  graph stops inside the same prefix), otherwise the prefix grows
  geometrically until it covers every edge.

## Run

In grading, the program reads the graph from the only file in `/input`
and writes the answer to the matching file in `/output`:

```sh
python3 main.py
```

For local use, when `/input` does not exist it reads stdin and writes
stdout instead:

```sh
printf '4 5\n0 1 1\n1 2 2\n2 3 3\n0 3 10\n0 2 4\n' | python3 main.py
# 6
```

Input: first line `n m`, then `m` lines `u v w` with 0-based vertices.
Output: one line, the MST total weight, or `-1` if disconnected
(a single vertex answers `0`).

## License

MIT — see [LICENSE](LICENSE).
