# Shortest Path Blitz: Fastest Solver Wins

![make.fun competition](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)
![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/af3r/shortest-path-blitz/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/af3r/shortest-path-blitz/reward.svg)

An entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) on make.fun.

A single-source shortest path solver for large sparse directed graphs with
non-negative integer edge weights (up to 10^12, path totals past 2^53, so all
arithmetic is exact Python `int`). The entry that answers every hidden case
exactly in the least CPU time wins.

`main.py` (Python 3.13, standard library only, no network) reads one case from
`/input/<id>.in` and writes its answers to `/output/<id>.out` — standard input
and output are not used. Input: `N M Q`, then `M` lines `u v w` (directed
edge), then `Q` lines `s t`. Output: one line per query, the exact minimum
total weight from `s` to `t`, or `-1` when unreachable (`0` when `s == t`).

## How it is fast

- Queries are grouped by source; Dijkstra runs once per distinct source and
  stops as soon as every target asked from that source is settled. Duplicate
  `(source, target)` pairs are answered from a single run.
- The heap holds one packed integer per entry, `(distance << 15) | node`,
  instead of a `(distance, node)` tuple — node ids fit in 15 bits
  (N ≤ 25,000), so ordering is identical and pushes/pops skip tuple
  allocation and comparison.
- Targets are marked in a reusable `bytearray`, so settling a node costs one
  array lookup instead of a dict operation per heap pop.
- The distance array is reused across sources; only the entries a source
  touched are reset afterwards, so a many-source case pays O(reach) per
  source instead of O(N).
- The whole input is parsed at once with `map(int, data.split())`, and the
  `M == 0` case is answered without any search.

Local dev-grade result (kit's own scorer, 4/4 public examples, score 100):
practice case `p1-practice` runs in ~80–90 ms in-process on this machine
(Python 3.12; grading uses Python 3.13), against a 1600 ms dev cap.

Run it locally with the competition kit:

```
node cli/makefun.mjs grade-local --kit <kit dir> --bot <this repo> --driver docker
```

Licensed under the MIT License.
