"""Shortest Path Blitz solver.

One Dijkstra run per distinct query source, stopping as soon as every
target asked from that source is settled. Heap entries pack the distance
and node into a single int (node < 32768), which compares faster than
tuples. With few sources, distance/mark arrays are allocated fresh per
source (C-speed fill); with many sources they are shared and only the
touched nodes are reset, so a source never pays O(N) for a small reach.
"""

from heapq import heappop, heappush
from os import listdir


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    n, m, q = nums[0], nums[1], nums[2]

    if m == 0:  # no edges: only s == t is reachable, at cost 0
        it = iter(nums[3:])
        out = ["0" if s == t else "-1" for s, t in zip(it, it)]
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write("\n".join(out))
            fh.write("\n")
        return

    adj = [[] for _ in range(n)]
    eend = 3 + 3 * m
    it = iter(nums[3:eend])
    for u, v, w in zip(it, it, it):
        if u != v:  # a self-loop can never shorten a path (w >= 0)
            adj[u].append((v, w))

    # Group queries by source; s == t answers 0 without any search.
    groups = {}
    ans = [0] * q
    it = iter(nums[eend:])
    idx = 0
    for s, t in zip(it, it):
        if s != t:
            ans[idx] = -1
            try:
                groups[s].append((t, idx))
            except KeyError:
                groups[s] = [(t, idx)]
        idx += 1

    inf = 1 << 62  # above any real path: at most 24999 * 10**12
    fresh = len(groups) * n <= 300000
    # Small integer weights: Dial's bucket queue beats a binary heap.
    # Tentative distances in the queue span at most maxw, so maxw + 1
    # circular buckets suffice; a bitmask finds the next live bucket
    # in O(1) even when distances jump. Only worth it on big graphs
    # with few sources (the bucket setup is per source).
    maxw = -1
    if m >= 4000 and len(groups) <= 8:
        maxw = max(nums[5:eend:3])
        if maxw > 128:
            maxw = -1
    if not fresh:
        dist = [inf] * n
        mark = bytearray(n)

    for s, g in groups.items():
        if fresh:
            dist = [inf] * n
            mark = bytearray(n)
            remaining = 0
            for t, _ in g:
                if not mark[t]:
                    mark[t] = 1
                    remaining += 1
            dist[s] = 0
            if maxw >= 0:
                width = maxw + 1
                buckets = [[] for _ in range(width)]
                bit = [1 << i for i in range(width)]
                buckets[0].append(s)
                live = 1
                cur = 0
                curd = 0
                done = False
                while live and not done:
                    bucket = buckets[cur]
                    if not bucket:
                        rest = live >> cur
                        if rest:
                            step = (rest & -rest).bit_length() - 1
                        else:
                            step = (live & -live).bit_length() - 1 + width - cur
                        curd += step
                        cur += step
                        if cur >= width:
                            cur -= width
                        bucket = buckets[cur]
                    while bucket:
                        u = bucket.pop()
                        if dist[u] != curd:
                            continue
                        if mark[u]:
                            remaining -= 1
                            if remaining == 0:
                                done = True
                                break
                        for v, w in adj[u]:
                            nd = curd + w
                            if nd < dist[v]:
                                dist[v] = nd
                                slot = cur + w
                                if slot >= width:
                                    slot -= width
                                buckets[slot].append(v)
                                live |= bit[slot]
                    live &= ~bit[cur]
            else:
                heap = [s]
                while heap:
                    x = heappop(heap)
                    u = x & 32767
                    d = x >> 15
                    if d != dist[u]:
                        continue
                    if mark[u]:
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            heappush(heap, (nd << 15) | v)
        else:
            targets = []
            for t, _ in g:
                if not mark[t]:
                    mark[t] = 1
                    targets.append(t)
            remaining = len(targets)
            touched = [s]
            dist[s] = 0
            heap = [s]
            while heap:
                x = heappop(heap)
                u = x & 32767
                d = x >> 15
                if d != dist[u]:
                    continue
                if mark[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        if dv == inf:
                            touched.append(v)
                        dist[v] = nd
                        heappush(heap, (nd << 15) | v)
        for t, i in g:
            dt = dist[t]
            if dt != inf:
                ans[i] = dt
        if not fresh:
            for t in targets:
                mark[t] = 0
            for v in touched:
                dist[v] = inf

    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(map(str, ans)))
        fh.write("\n")


main()
