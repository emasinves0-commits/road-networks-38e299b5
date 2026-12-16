"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra over every map, with the frontier structure chosen
by the map's largest road length, which the build loop tracks for free:

- all roads length 0: plain DFS reachability (every distance is 0);
- largest road <= 16: Dial's algorithm, circular buckets scanned in
  distance order (zero-length test, small-weight grids) -- no heapq
  import is paid at all on such a test;
- largest road <= 256: Dial buckets indexed by a heap of the bucket
  distances that are currently nonempty, so a long chain of medium
  roads cannot force a scan over empty distances;
- otherwise: binary heap with entries packed as one integer
  (distance * 8192 + node).

Roads are stored packed as (head << 20) | length in per-node lists;
self-loops are dropped while building because they can never shorten
a distance.  Answers accumulate as nodes settle, so unreachable nodes
cost nothing beyond the roads that were read.
"""

import os

INF = 1 << 62
WMASK = (1 << 20) - 1

_heappush = None
_heappop = None
_heapify = None


def _load_heap():
    global _heappush, _heappop, _heapify
    if _heappush is None:
        from heapq import heappush, heappop, heapify
        _heappush = heappush
        _heappop = heappop
        _heapify = heapify
    return _heappush, _heappop, _heapify


def build(n, edges):
    """Adjacency lists of packed roads, plus the largest road length."""
    adj = [[] for _ in range(n)]
    cmax = 0
    it = iter(edges)
    for u, v, w in zip(it, it, it):
        if u != v:
            adj[u].append((v << 20) | w)
        if w > cmax:
            cmax = w
    return adj, cmax


def reachable_zero(n, hubs, adj):
    """Every road has length 0: reachable count, sum is 0."""
    seen = bytearray(n)
    stack = []
    for h in hubs:
        seen[h] = 1
        stack.append(h)
    cnt = 0
    while stack:
        u = stack.pop()
        cnt += 1
        for ed in adj[u]:
            v = ed >> 20
            if not seen[v]:
                seen[v] = 1
                stack.append(v)
    return cnt, 0


def dial_scan(n, hubs, adj, cmax):
    """Dial's algorithm scanning circular buckets in distance order."""
    dist = [INF] * n
    size = 1
    while size <= cmax:
        size <<= 1
    mask = size - 1
    buckets = [[] for _ in range(size)]
    queued = 0
    for h in hubs:
        dist[h] = 0
        buckets[0].append(h)
        queued += 1
    cnt = 0
    total = 0
    cur = 0
    while queued:
        b = buckets[cur & mask]
        if not b:
            cur += 1
            continue
        while b:
            u = b.pop()
            queued -= 1
            if dist[u] != cur:
                continue
            cnt += 1
            total += cur
            for ed in adj[u]:
                nd = cur + (ed & WMASK)
                v = ed >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd & mask].append(v)
                    queued += 1
        if cnt == n:
            break
        cur += 1
    return cnt, total


def dial_heap(n, hubs, adj, cmax):
    """Dial buckets plus a heap of the nonempty bucket distances."""
    heappush, heappop, _ = _load_heap()
    dist = [INF] * n
    size = 1
    while size <= cmax:
        size <<= 1
    mask = size - 1
    buckets = [[] for _ in range(size)]
    for h in hubs:
        dist[h] = 0
        buckets[0].append(h)
    heap = [0]
    cnt = 0
    total = 0
    while heap:
        cur = heappop(heap)
        b = buckets[cur & mask]
        if not b:
            continue
        while b:
            u = b.pop()
            if dist[u] != cur:
                continue
            cnt += 1
            total += cur
            for ed in adj[u]:
                nd = cur + (ed & WMASK)
                v = ed >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    nb = buckets[nd & mask]
                    if not nb and nd != cur:
                        heappush(heap, nd)
                    nb.append(v)
        if cnt == n:
            break
    return cnt, total


def heap_dijkstra(n, hubs, adj):
    """Binary-heap Dijkstra, heap entries packed as distance*8192+node."""
    heappush, heappop, heapify = _load_heap()
    dist = [INF] * n
    heap = list(hubs)
    for h in hubs:
        dist[h] = 0
    heapify(heap)
    cnt = 0
    total = 0
    while heap:
        e = heappop(heap)
        d = e >> 13
        u = e & 8191
        if d != dist[u]:
            continue
        cnt += 1
        total += d
        if cnt == n:
            break
        for ed in adj[u]:
            nd = d + (ed & WMASK)
            v = ed >> 20
            if nd < dist[v]:
                dist[v] = nd
                heappush(heap, (nd << 13) | v)
    return cnt, total


def solve_map(n, m, hubs, edges):
    if m == 0 or len(hubs) == n:
        return len(hubs) if m == 0 else n, 0
    adj, cmax = build(n, edges)
    if cmax == 0:
        return reachable_zero(n, hubs, adj)
    if cmax <= 16:
        return dial_scan(n, hubs, adj, cmax)
    if cmax <= 256:
        return dial_heap(n, hubs, adj, cmax)
    return heap_dijkstra(n, hubs, adj)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    lines = []
    pos = 1
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        hubs = nums[pos + 3:pos + 3 + s]
        edges = nums[pos + 3 + s:pos + 3 + s + 3 * m]
        pos += 3 + s + 3 * m
        cnt, total = solve_map(n, m, hubs, edges)
        lines.append(f"{cnt} {total}")
    with open(out_dir + "/" + name[:-2] + "out", "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
