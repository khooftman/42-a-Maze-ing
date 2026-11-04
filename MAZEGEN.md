# mazegen

A reusable maze generator. It builds perfect mazes (one path between any
two cells) or Pac-Man-style boards (fully connected, with loops and very
few dead ends), reproducibly from a seed, and can solve them.
Requires Python 3.10+ and has no dependencies.

## Installation

    pip install mazegen-1.0.0-py3-none-any.whl

## Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit_node=(19, 14))
gen.generate()           # perfect maze by default
print(gen.solve())       # e.g. ['E', 'E', 'S', ...]
```

## Custom parameters

| Parameter        | Description                                                  |
|------------------|--------------------------------------------------------------|
| `width`, `height`| Size in cells, at least 3 each                               |
| `entry`          | `(x, y)` of the entry cell                                   |
| `exit_node`      | `(x, y)` of the exit cell, must differ from `entry`          |
| `seed`           | Optional int. Same seed and parameters give the same maze    |
| `reserved_cells` | Optional set of `(x, y)` cells that are never opened         |

`generate(perfect=True)` builds a perfect maze. `generate(perfect=False)`
builds a Pac-Man-style board.

```python
gen = MazeGenerator(30, 20, (0, 0), (29, 19), seed=42,
                    reserved_cells={(5, 5), (6, 5)})
gen.generate(perfect=False)
```

Invalid parameters (size below 3x3, out-of-bounds or identical
entry/exit) raise `ValueError`.

Each `generate()` call reseeds with `seed`, so calling it twice gives the
same maze. To get a different one, change `gen.seed` first.

## Accessing the structure and a solution

- `gen.grid` is a `list[list[int]]` indexed as `gen.grid[y][x]`. Each
  value is a 4-bit mask of closed walls: North=1, East=2, South=4,
  West=8 (15 = fully closed, 0 = fully open).
- `gen.solve()` returns the shortest path from entry to exit as a list
  of moves (`"N"`, `"E"`, `"S"`, `"W"`), or `[]` if there is none.

```python
for row in gen.grid:
    print("".join(f"{cell:X}" for cell in row))

path = gen.solve()
print("".join(path))
```

Other attributes: `gen.width`, `gen.height`, `gen.entry`, `gen.exit`,
`gen.seed`, `gen.reserved_cells`.