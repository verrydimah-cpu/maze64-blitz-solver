# maze64-blitz-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) [![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/verrydimah-cpu/maze64-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) [![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/verrydimah-cpu/maze64-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of up to 64 mazes in pure Python 3.13
(standard library only), built for the make.fun "64-Maze Blitz" bounty.

## How it works

The program reads one batch from `/input/<id>.in` (first line `T`; per maze
a line `R C` then `R` rows of `C` characters from `.#SE`) and writes the
fewest steps from `S` to `E` per maze — or `-1` when unreachable — one per
line to `/output/<id>.out`. An optional argv path overrides the
`/input`//`/output` convention for local testing.

Each maze is padded with a wall row above and below, and each row's newline
acts as a wall cell, so steps off the grid land on marked cells and rows
never run together. Two exact breadth-first searches are picked per maze by
open-cell fraction:

- **Bit-parallel BFS** (at least 55% open): the padded grid becomes one big
  int, one bit per cell. A whole BFS layer is four shifts, three ORs and
  two ANDs in C, so a layer costs microseconds regardless of frontier size.
  A layer cap at the break-even point against the cell search falls back to
  it, bounding the loss on a winding maze that happens to be open.
- **Cell BFS** (corridor mazes — perfect, serpentine, spiral — where the
  answer runs to thousands of layers but each frontier is a cell or two):
  flat padded grid, visited as a `bytearray` with walls and row breaks
  pre-marked, one list as the queue with a head index; neighbours are
  `+-1` and `+-W` with no bounds checks beyond the visited byte.

## License

MIT — see [LICENSE](LICENSE).
