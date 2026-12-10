# shortest-path-blitz-fast

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/anggiicopratama/shortest-path-blitz-fast/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/anggiicopratama/shortest-path-blitz-fast/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

An exact adaptive shortest-path solver for the [Shortest Path Blitz bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6), built with Python 3.13 and the standard library only.

- Entry fee: $0
- Entries close: 2026-12-12 23:00 UTC
- Deliverable: `main.py` at the repository root
- Input: `/input/<id>.in`
- Output: `/output/<id>.out`

## Solver

The solver reuses work across queries. Dense unique-target sets use full per-source searches and distance maps with no per-node target lookup; other cases group queries by source and target and stop after all targets are settled. It selects among:

- a linear scan for graphs whose edges all point forward in node-id order;
- a Dial bucket queue for maximum edge weights up to 64;
- packed-integer Dijkstra heaps with deferred `heappushpop` for general weights.

Large inputs use the C `_json` scanner; very small graphs and no-edge cases use a lightweight parser and dense search. Small-source cases use fresh distance and target tables, while many-source cases reuse distance storage and only reset touched nodes. Cyclic GC is disabled for the one-shot process, and POSIX I/O plus `_exit` avoid unnecessary shutdown work.

## Local grading

Run from the unpacked kit directory:

```sh
node cli/makefun.mjs grade-local --kit . --bot ../solution --driver process --worktree
```

The process driver runs locally without Docker. Its sandbox metadata differs from the production sandbox.

## Validation

```sh
python3.13 -m unittest -v
```

The suite covers edge cases, exact answers above 2^53, both heap and bucket-queue paths, fresh and reused storage, forward graphs, duplicate queries, and 400 randomized comparisons against an independent reference implementation.

---

<sub>Entered on [make.fun](https://make.fun/?ref=8y56y4k7&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
