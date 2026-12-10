"""Shortest Path Blitz: fastest exact solver (Python 3.13, stdlib only)!

Reads one case from /input/<id>.in ("N M Q", then M directed edges
"u v w" with 0 <= w <= 10^12, then Q queries "s t") and writes one
exact minimum total weight per query to /output/<id>.out, or -1 when
the target is unreachable.

Speed comes from doing the least work the brief allows:

* Integers are parsed in one C-level sweep (map(int, data.split()))
  and the edge/query columns are taken as strided slices, so the
  Python-level loops only touch each edge and query once.
* Queries are grouped by source and duplicate pairs collapse into a
  target set, so each different source is searched once no matter how
  many queries repeat it (50,000 queries over 25 pairs cost 6 runs).
* Each search is Dijkstra over adjacency tuples that stops the moment
  every target asked from that source has been settled -- it never
  floods the rest of the graph.  Self-loops are dropped while building
  the adjacency (weights are non-negative, so they can never help).
* With few sources each search gets a fresh distance list (cheaper
  than tracking touched nodes); with many sources one list is reused
  and only the nodes a search actually touched are reset afterwards,
  so hundreds of small sources never pay for a fresh N-entry list each.
* When every weight is 0, 1 or 2, a circular-bucket Dial search
  (bucket index = distance mod (max weight + 1), valid because every
  pending distance lies within one max-weight window of the current
  distance) replaces the heap, so the many-ties graphs avoid heap
  log factors entirely.
* Distances stay exact Python integers end to end; answers past 2^53
  print exactly.
"""

import os
from heapq import heappop, heappush

_INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    n, m, _q = nums[0], nums[1], nums[2]
    edge_end = 3 + 3 * m
    sources = nums[edge_end::2]
    targets = nums[edge_end + 1 :: 2]

    if m == 0:
        return (
            "\n".join("0" if s == t else "-1" for s, t in zip(sources, targets))
            + "\n"
        ).encode()

    us = nums[3:edge_end:3]
    vs = nums[4:edge_end:3]
    ws = nums[5:edge_end:3]
    max_w = max(ws)

    adj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            adj[u].append((v, w))

    # Group distinct targets by source.
    by_source = {}
    for s, t in zip(sources, targets):
        group = by_source.get(s)
        if group is None:
            by_source[s] = {t}
        else:
            group.add(t)

    # Fresh distance lists win when there are few sources; touched-node
    # reset wins when hundreds of sources share one large graph.
    reuse = len(by_source) * n > 200_000
    dist = [_INF] * n
    is_target = bytearray(n)
    settled = bytearray(n)
    answers = {}
    push = heappush
    pop = heappop
    inf = _INF

    for s, group in by_source.items():
        remaining = len(group)
        for t in group:
            is_target[t] = 1
        if reuse:
            touched = [s]
        else:
            dist = [inf] * n
            touched = None
            settled = bytearray(n)
        dist[s] = 0

        if max_w <= 2:
            # Circular-bucket Dial search for tiny integer weights.
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            buckets[0].append(s)
            pending = 1
            cur = 0
            while remaining and pending:
                bucket = buckets[cur % width]
                if not bucket:
                    cur += 1
                    continue
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if settled[u] or dist[u] != cur:
                        continue
                    settled[u] = 1
                    if is_target[u]:
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            if touched is not None and dist[v] == inf:
                                touched.append(v)
                            dist[v] = nd
                            buckets[nd % width].append(v)
                            pending += 1
                cur += 1
        else:
            heap = [(0, s)]
            while heap and remaining:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if is_target[u]:
                    remaining -= 1
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if touched is not None and dist[v] == inf:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))

        answers[s] = {
            t: (dist[t] if dist[t] != inf else -1) for t in group
        }
        if touched is not None:
            for x in touched:
                dist[x] = inf
                settled[x] = 0
        for t in group:
            is_target[t] = 0

    return (
        "\n".join(str(answers[s][t]) for s, t in zip(sources, targets)) + "\n"
    ).encode()


def main():
    try:
        name = os.listdir("/input")[0]
    except (FileNotFoundError, IndexError):
        import sys

        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as handle:
        result = solve(handle.read())
    out_name = name[:-2] + "out" if name.endswith(".in") else name + ".out"
    try:
        with open("/output/" + out_name, "wb") as handle:
            handle.write(result)
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_name, "wb") as handle:
            handle.write(result)


main()
