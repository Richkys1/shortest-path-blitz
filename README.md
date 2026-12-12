# Shortest Path Blitz

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Richkys1/shortest-path-blitz/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Richkys1/shortest-path-blitz/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fastest-solver entry for the make.fun Shortest Path Blitz bounty: exact
directed shortest paths (non-negative integer weights up to 10^12) for up
to 50,000 queries on graphs up to 25,000 nodes / 60,000 edges, in pure
Python 3.13 standard library.

## Approach

- Parse the whole case with `map(int, data.split())` and build adjacency
  lists in one zip-iterator pass, dropping self-loops (they can never
  shorten a path when weights are non-negative).
- Group queries by source; `s == t` answers 0 with no search, and an
  edgeless case is answered directly.
- One Dijkstra run per distinct source, stopping the moment every target
  asked from that source is settled — never searching past the last
  target, never repeating work for duplicate query pairs.
- Heap entries pack `(distance, node)` into a single int
  (`distance << 15 | node`, valid since nodes < 32768), which compares
  faster than tuples in `heapq`.
- Small integer weights (max edge weight ≤ 128 on a large graph with few
  sources) switch to Dial's circular bucket queue with a bitmask to find
  the next live bucket in O(1).
- Few sources: fresh distance/mark arrays per source (C-speed fill).
  Many sources: shared arrays reset only on touched nodes, so a source
  with a small reach never pays O(N).
- Exact integer arithmetic throughout; answers can exceed 2^53.

## Run

The grader places one case in `/input/<id>.in`; `main.py` writes answers
to `/output/<id>.out`, one per query line, `-1` when unreachable.

Referral code: `xmc7n7gx`

## License

MIT
