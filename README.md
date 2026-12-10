# Shortest Path Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/jakwifiid78-png/shortest-path-blitz-dec11/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/jakwifiid78-png/shortest-path-blitz-dec11/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact single-source shortest-path solver for large sparse directed
graphs (Python 3.13, standard library only). Reads one case from
`/input/<id>.in` (`N M Q`, then `M` directed edges `u v w` with
`0 <= w <= 10^12`, then `Q` queries `s t`) and writes one exact
minimum total weight per query to `/output/<id>.out`, or `-1` when
the target is unreachable.

Queries are grouped by source with duplicate pairs collapsed, each
search stops once every target asked from that source is settled,
and graphs whose weights are all 0, 1 or 2 use a circular-bucket
Dial search instead of a heap. Distances stay exact integers, so
answers past 2^53 print exactly.

Run:

```bash
python3 main.py
```
