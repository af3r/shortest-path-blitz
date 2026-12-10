#!/usr/bin/env python3
"""Shortest Path Blitz — single-source shortest path solver.

Reads the case from /input/<id>.in, writes answers to /output/<id>.out.
Python 3.13, standard library only.

Strategy
--------
* Parse the whole file at once with map(int, bytes.split()).
* Build an adjacency list once.
* Group queries by source; run Dijkstra once per distinct source and stop
  as soon as every target asked from that source is settled.
* Duplicate (source, target) pairs are answered from one run.
* s == t answers 0 without any search; M == 0 needs no search at all.
* All arithmetic is exact Python int (paths can pass 2**53).
* Speed details: targets are marked in a reusable bytearray (no per-pop
  dict work); the distance array is reused across sources and only the
  touched entries are reset to INF afterwards, so many-source cases pay
  O(reach) instead of O(N) per source.
"""
import os
from heapq import heappush, heappop

INF = 1 << 62  # max possible path: 25_000 edges * 10**12 < 2.5e16 < INF


def solve() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    name = names[0]
    case_id = name[:-3]

    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- adjacency: list of lists of (v, w) ----
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))

    # ---- group queries by source, then by target ----
    # src_targets[s] = {t: [query indices]}
    src_targets = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        d = src_targets.get(s)
        if d is None:
            src_targets[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    ans = [0] * q

    if m == 0:
        # No edges: only s == t is reachable (distance 0), everything else -1.
        for s, tgts in src_targets.items():
            for t, idxs in tgts.items():
                if t != s:
                    for qi in idxs:
                        ans[qi] = -1
        write_out(out_dir, case_id, ans)
        return

    heappush_local = heappush
    heappop_local = heappop
    dist = [INF] * n
    want = bytearray(n)
    touched = []

    for s, tgts in src_targets.items():
        remaining = 0
        for t, idxs in tgts.items():
            if t == s:
                for qi in idxs:
                    ans[qi] = 0
            else:
                want[t] = 1
                remaining += 1
        if remaining:
            dist[s] = 0
            touched.append(s)
            heap = [s]
            while heap:
                key = heappop_local(heap)
                d = key >> 15
                u = key & 32767
                if d != dist[u]:
                    continue
                if want[u]:
                    want[u] = 0
                    for qi in tgts[u]:
                        ans[qi] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        heappush_local(heap, (nd << 15) | v)
            for v in touched:
                dist[v] = INF
            del touched[:]
        # Targets still marked are unreachable (skipped when all settled).
        if remaining:
            for t, idxs in tgts.items():
                if want[t]:
                    want[t] = 0
                    for qi in idxs:
                        ans[qi] = -1

    write_out(out_dir, case_id, ans)


def write_out(out_dir: str, case_id: str, ans) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    solve()
