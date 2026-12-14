# u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/piposfriday-ops/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/piposfriday-ops/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of up to 64 grid mazes, built for speed in pure Python 3.13 (standard library only).

## Approach

Two exact breadth-first searches, chosen per maze by how the search unfolds:

- **Bit-parallel BFS** (default): each maze is packed into one Python big integer, one bit per cell, keeping each row's newline as a wall bit so steps cannot wrap around the edges. The whole frontier expands with four shifts masked against unvisited cells — every loop operation runs in C, so a distance layer costs a handful of big-int ops instead of one Python step per cell. This wins on open grids, caves, rooms and random walls.
- **Per-cell BFS escape**: in serpentine, spiral and perfect mazes the frontier stays a few cells wide for thousands of layers and big-int ops stop paying. If the frontier is still tiny after 16 layers in a corridor-density maze (under 52% open cells), or after 160 layers in any maze, the remaining bitmask converts to a bytearray grid and the search finishes cell by cell over a flat queue padded with wall rows, starting from exactly the current frontier at exactly the current distance.

Parsing uses C primitives only: `bytes.find` for headers and S/E positions, `bytes.translate` plus `int(..., 2)` to pack the grid into the bitmask, and `int.bit_count` for open-cell density.

Local timings (solve only, this machine): public practice test (~212k cells) ~8 ms; 17 open 120x120 mazes ~13 ms; 39 serpentine corridors with answers of 3184 ~55 ms; 31 perfect 90x90 mazes ~32 ms. Verified against all three public examples and fuzzed against a naive BFS on hundreds of random batches including 2xN / Nx2 corridors, boxed starts, diagonal-only exits and unreachable goals.

## Run it

The grader places one input file in `/input/`; the program writes the matching `.out` file to `/output/`:

```sh
python3 main.py
```

For the public sample, stdin/stdout works too when there is no `/input` directory:

```sh
python3 main.py < sample.txt
```

Input: first line `T`, then per maze a line `R C` followed by `R` rows of `C` characters (`.` open, `#` wall, `S` start, `E` exit). Output: one line per maze, the fewest 4-directional steps from `S` to `E`, or `-1` if unreachable.

---

<sub>Entered on [make.fun](https://make.fun/?ref=fwqy9eyv&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
