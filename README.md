# maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sagabolt/maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sagabolt/maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path solver for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty ($2 in USDC). One Python 3.13 program, standard library only, no network. It reads a batch of up to 64 grid mazes from the single file in `/input` and writes the minimum number of 4-directional steps from `S` to `E` (or `-1`) per maze to `/output/<id>.out`.

The solver is a bit-parallel BFS: each maze becomes one big integer, one bit per cell, so a whole BFS level is a few big-int shifts and ORs executed in C instead of a Python loop over cells. The one case that wastes work is a long narrow corridor — frontier of a cell or two, thousands of levels — so there it switches to a plain cell BFS and switches back if the frontier widens again. Both modes are exact BFS; every answer is the true optimum, verified against an independent reference BFS on structured edge cases and hundreds of random mazes.

## Run it

```sh
python3.13 main.py
```

Reads the batch from the single file in `/input` (or stdin when run locally without `/input`), writes one answer line per maze to `/output/<id>.out` (or stdout locally). Python 3.13, standard library only.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
