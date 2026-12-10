"""Shortest Path Blitz solver (exact, stdlib only).

Input format: "N M Q", then M directed edges "u v w" (weights are
non-negative, up to 10^12), then Q queries "s t".  For every query we
print the exact cheapest total weight from s to t, or -1 if t cannot
be reached from s.

Approach, kept deliberately lean for speed:

- Parse every integer in one sweep and take the edge/query columns as
  strided slices, avoiding per-token Python work.
- Group queries by their source node; repeated (s, t) pairs collapse,
  so each distinct source is searched exactly once.
- Run Dijkstra from a source but stop as soon as every target asked
  from that source has been settled.
- Self-loops are skipped while building adjacency: with non-negative
  weights they can never improve a distance.
- When all weights are 0, 1 or 2, use a circular-bucket Dial search
  instead of a heap: pending distances always lie within one
  max-weight window, so bucket = distance mod (max_w + 1) is safe.
- Distances are exact Python ints throughout, so answers beyond
  2^53 still print correctly.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return b""
    node_count, edge_count = numbers[0], numbers[1]
    edges_end = 3 + 3 * edge_count
    query_sources = numbers[edges_end::2]
    query_targets = numbers[edges_end + 1 :: 2]

    if edge_count == 0:
        lines = [
            "0" if s == t else "-1"
            for s, t in zip(query_sources, query_targets)
        ]
        return ("\n".join(lines) + "\n").encode()

    tails = numbers[3:edges_end:3]
    heads = numbers[4:edges_end:3]
    weights = numbers[5:edges_end:3]
    max_weight = max(weights)

    adjacency = [[] for _ in range(node_count)]
    for tail, head, weight in zip(tails, heads, weights):
        if tail != head:
            adjacency[tail].append((head, weight))

    targets_by_source = {}
    for source, target in zip(query_sources, query_targets):
        bucket = targets_by_source.get(source)
        if bucket is None:
            targets_by_source[source] = {target}
        else:
            bucket.add(target)

    # Many sources on a big graph: reuse one distance array and reset
    # only touched nodes.  Few sources: a fresh array is cheaper.
    reuse_arrays = len(targets_by_source) * node_count > 200_000
    distance = [INF] * node_count
    wanted = bytearray(node_count)
    done = bytearray(node_count)
    answers = {}

    for source, targets in targets_by_source.items():
        remaining = len(targets)
        for target in targets:
            wanted[target] = 1
        if reuse_arrays:
            touched = [source]
        else:
            distance = [INF] * node_count
            done = bytearray(node_count)
            touched = None
        distance[source] = 0

        if max_weight <= 2:
            width = max_weight + 1
            buckets = [[] for _ in range(width)]
            buckets[0].append(source)
            pending = 1
            current = 0
            while remaining and pending:
                bucket = buckets[current % width]
                if not bucket:
                    current += 1
                    continue
                while bucket:
                    node = bucket.pop()
                    pending -= 1
                    if done[node] or distance[node] != current:
                        continue
                    done[node] = 1
                    if wanted[node]:
                        remaining -= 1
                        if not remaining:
                            break
                    for neighbour, weight in adjacency[node]:
                        candidate = current + weight
                        if candidate < distance[neighbour]:
                            if touched is not None and distance[neighbour] == INF:
                                touched.append(neighbour)
                            distance[neighbour] = candidate
                            buckets[candidate % width].append(neighbour)
                            pending += 1
                current += 1
        else:
            heap = [(0, source)]
            while heap and remaining:
                dist_here, node = heappop(heap)
                if dist_here != distance[node]:
                    continue
                if wanted[node]:
                    remaining -= 1
                    if not remaining:
                        break
                for neighbour, weight in adjacency[node]:
                    candidate = dist_here + weight
                    if candidate < distance[neighbour]:
                        if touched is not None and distance[neighbour] == INF:
                            touched.append(neighbour)
                        distance[neighbour] = candidate
                        heappush(heap, (candidate, neighbour))

        answers[source] = {
            target: (distance[target] if distance[target] != INF else -1)
            for target in targets
        }
        if touched is not None:
            for node in touched:
                distance[node] = INF
                done[node] = 0
        for target in targets:
            wanted[target] = 0

    lines = [
        str(answers[s][t]) for s, t in zip(query_sources, query_targets)
    ]
    return ("\n".join(lines) + "\n").encode()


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
