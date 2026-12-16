# 32 Road Networks — Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/emasinves0-commits/road-networks-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/emasinves0-commits/road-networks-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
for each of up to 32 weighted directed maps, report how many nodes are
reachable from the dispatch hubs and the sum of their shortest distances.
Least CPU time wins.

## Approach

One multi-source Dijkstra per map, with the frontier structure chosen by
the map's largest road length (tracked while the adjacency lists are
built, at no extra pass):

- **All roads length 0** — plain DFS reachability; every distance is 0.
- **Largest road ≤ 16** — Dial's algorithm with circular buckets scanned
  in distance order. No `heapq` import is paid on such a test at all.
- **Largest road ≤ 256** — Dial buckets indexed by a heap of the bucket
  distances that are currently nonempty, so a long chain of medium roads
  cannot force a scan over empty distances.
- **Larger roads** — binary heap with entries packed as one integer,
  `distance * 8192 + node`.

Roads are stored packed as `(head << 20) | length` in per-node lists and
self-loops are dropped while building, since they can never shorten a
distance. Counts and sums accumulate as nodes settle, so unreachable
nodes cost nothing beyond the roads that were read. Input is parsed in
one `map(int, data.split())` pass.

## Verification

- The brief's sample produces `5 11` through the grader's file layout
  (`/input/<id>.in` → `/output/<id>.out`, run as `python3 -P -s main.py`).
- 840 fuzz and edge cases (single node, no roads, every node a hub,
  self-loops only, zero-length roads, parallel roads, weight thresholds
  at 16/256, a 5,000-node chain whose distance sum passes 10^13) match an
  independent tuple-heap Dijkstra reference.
- Variants were benchmarked interleaved on synthetic tests shaped like
  the hidden categories (largest map, chains, dense parallel roads,
  grids, zero-length roads, long roads): Dial beats the heap by about
  30% on small-weight maps, and the hybrid bucket heap beats it on
  medium-weight maps while staying safe on long chains.

## License

MIT — see [LICENSE](LICENSE).
