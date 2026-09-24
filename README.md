*This project has been created as part of the 42 curriculum by khooftma and xxxxxx*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and solver. Given a configuration file, it builds a grid-based maze — either a **perfect maze** (exactly one path between any two cells, no loops) or a **Pac-Man-style board** (fully connected, no large open areas, at least two independent routes between entry and exit, rare dead ends) — writes it to a hexadecimal-encoded output file, and displays it interactively in the terminal.

Every generated maze also contains a fixed, walled-off "42" watermark pattern near its center, rendered as unreachable closed cells with a solid colour fill.

The core generation and solving logic is packaged separately (`mazegen`) as a fully generic engine, so it can be reused as a standalone library in future projects, independent of this CLI's display code and independent of the "42" pattern itself.

## Project structure

```
a_maze_ing.py        # Entry point: parses config, builds the maze, writes output, starts the UI
display.py           # Terminal/ANSI rendering and the interactive control loop
watermark.py          # Project-specific "42" pattern (outside the reusable package)
src/mazegen/
  generator.py        # MazeGenerator: the reusable, generic maze engine
  __init__.py
config.txt            # Default configuration file
```

## Instructions

### Requirements
- Python 3.10+
- No external runtime dependencies (see `pyproject.toml`)

### Setup and run

```bash
make install   # creates a virtualenv and installs dependencies
make run       # runs python3 a_maze_ing.py config.txt
```

Or manually:

```bash
python3 a_maze_ing.py config.txt
```

`config.txt` is a plain text config file (see format below). You can point the program at any config file by passing its path as the single argument.

### Other Makefile targets

| Target | Purpose |
|---|---|
| `make install` | Install project dependencies |
| `make run` | Run the main program |
| `make debug` | Run the main program under `pdb` |
| `make clean` | Remove `__pycache__`, `.mypy_cache`, and other build artifacts |
| `make lint` | Run `flake8` and `mypy` with the mandatory flags |
| `make lint-strict` | Run `flake8` and `mypy --strict` |
| `make build-pkg` | Build the reusable `mazegen` package (wheel/sdist) |

### Interactive controls

Once running, the maze is displayed and the program waits for a command:

| Key | Action |
|---|---|
| `1` | Re-generate a new maze and display it |
| `2` | Show / hide the shortest path from entry to exit |
| `3` | Cycle the wall colour |
| `4` | Cycle the "42" pattern colour |
| `5` | Quit |

## Configuration file format

One `KEY=VALUE` pair per line. Lines starting with `#` are comments and are ignored.

| Key | Description | Example |
|---|---|---|
| `WIDTH` | Maze width in cells | `WIDTH=15` |
| `HEIGHT` | Maze height in cells | `HEIGHT=15` |
| `ENTRY` | Entry coordinates `x,y` | `ENTRY=0,0` |
| `EXIT` | Exit coordinates `x,y` | `EXIT=13,14` |
| `OUTPUT_FILE` | Path to write the generated maze | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a perfect maze (single path, no loops); `False` for a Pac-Man-style board | `PERFECT=False` |
| `SEED` | *(optional)* Integer seed for reproducible generation | `SEED=42` |

Example (`config.txt`):

```
# Standard configuration for A-Maze-ing
WIDTH=15
HEIGHT=15
ENTRY=0,0
EXIT=13,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

## Output file format

- One hexadecimal digit per cell, encoding which of its 4 walls are closed:

  | Bit | Direction |
  |---|---|
  | 0 (LSB) | North |
  | 1 | East |
  | 2 | South |
  | 3 | West |

- Cells are written row by row, one row per line.
- After a blank line: entry coordinates, exit coordinates, and the shortest path from entry to exit as a string of `N`/`E`/`S`/`W` moves — each on its own line.

## Maze generation algorithm

**Perfect mode:** Randomized Kruskal's algorithm. Every wall between adjacent cells is treated as a candidate edge; edges are shuffled and processed one at a time, using a union-find (disjoint-set) structure to track which cells are already connected. A wall is only removed if the two cells it separates aren't already connected — this guarantees the result is a spanning tree of the grid: exactly one path between any two cells, no loops.

**Pac-Man mode:** Starts from a perfect maze (guaranteeing full connectivity), force-opens the four corners and the center cell, adds a batch of additional random interior walls to introduce loops (each candidate checked against the corridor-width rule below before being kept), then runs a dead-end reduction pass.

### Why Kruskal's

- It naturally produces a maze with **no bias toward long corridors or short dead ends** (unlike, say, a naive randomized DFS/backtracker, which tends to produce long winding passages).
- Because the result is always a true spanning tree, several of the subject's structural requirements — wall coherence, no 3×3 open areas, guaranteed connectivity — fall out of the algorithm's correctness by construction in perfect mode, rather than needing to be checked separately after the fact.
- The union-find structure is a well-understood, efficient (near O(1) amortized per operation with path compression) way to answer "are these two cells already connected?", which is the central question the algorithm needs to answer repeatedly.

The maze is solved with a **breadth-first search (BFS)** from entry to exit, which guarantees the shortest path in terms of number of moves (unlike DFS, which finds *a* path but not necessarily the shortest one).

### Maze validity guarantees (Pac-Man mode)

A perfect maze satisfies most of the subject's structural rules automatically, just from being a spanning tree. Pac-Man mode adds extra walls on top of that base to create loops, so each rule is enforced explicitly:

- **No corridor wider than 2 cells:** before keeping any randomly-chosen extra wall break, the generator checks every possible 3x3 window of cells that break could touch; if any window would end up with zero internal walls, the break is undone instead of kept.
- **At least two independent routes:** the four corners and the center cell are always force-opened (as required for a Pac-Man-style board), and a batch of additional random loop-adding breaks are attempted on top of that. In practice this produces a cyclomatic number (independent loop count) well above the required minimum of 2.
- **Dead ends stay rare:** after generation, a dedicated pass finds every remaining dead-end cell (exactly one open direction) and opens one additional wall for it, subject to the same corridor-width check above. This does not guarantee zero dead ends -- only that they become rare, matching the subject's "a couple are tolerated" wording -- a fully dead-end-free ("braided") maze is the bonus mode, not attempted here.

## Reusable module

The maze engine lives in `src/mazegen/generator.py` as the `MazeGenerator` class, fully independent of the CLI, config parsing, and display code. It has no dependencies outside the Python standard library, and no knowledge of the "42" pattern at all -- that logic lives entirely in this project's own `watermark.py`, outside the reusable package.

### Basic usage

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=15, height=15, entry=(0, 0), exit_node=(13, 14), seed=42)
gen.generate(perfect=False)   # False = Pac-Man style, True = perfect maze

# Access the generated structure
gen.grid             # List[List[int]]: one hex-bitmask wall value per cell
gen.reserved_cells    # Set[Tuple[int, int]]: cells the generator never opens a path through

# Get a solution
solution = gen.solve()   # List[str], e.g. ["E", "E", "S", ...]
```

### Custom parameters

`MazeGenerator(width, height, entry, exit_node, seed=None, reserved_cells=None)`:
- `seed` -- optional; omit it for non-reproducible randomness, or pass an integer for a deterministic maze.
- `reserved_cells` -- optional; a generic set of `(x, y)` coordinates the generator will never open a path through. Left as `None` (the default), the generator behaves as a plain maze generator with no special cells at all. This project uses it to embed the "42" watermark -- `watermark.py`'s `build_forty_two_pattern()` computes the coordinates and passes them in -- but the engine itself has no knowledge of what shape those cells form; a future project could use this same mechanism for any fixed obstacle.

Calling `generate(perfect=True)` produces a perfect maze; `generate(perfect=False)` produces a Pac-Man-style board.

### Installing the package

The package is published as a standalone wheel/sdist at the repository root (`mazegen-*.whl` / `mazegen-*.tar.gz`), buildable from source via:

```bash
make build-pkg
```

or manually:

```bash
python3 -m build
```

## Team and project management

- **Team members and roles:** <fill in>
- **Planning:** <describe your initial plan and how it evolved -- e.g. milestones, what took longer than expected>
- **What worked well / what could be improved:** <your reflection>
- **Tools used:** <e.g. git, flake8, mypy, pytest, specific editors/extensions>

## Resources

- [Maze generation algorithms -- Wikipedia overview](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Kruskal's algorithm -- Wikipedia](https://en.wikipedia.org/wiki/Kruskal%27s_algorithm)
- [Disjoint-set (union-find) data structure -- Wikipedia](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
- [Breadth-first search -- Wikipedia](https://en.wikipedia.org/wiki/Breadth-first_search)
- Python `typing`, `random`, and `os` standard library documentation

### AI usage disclosure

<Describe honestly, specifically. Example structure below -- replace with what actually happened:>

- AI was used to draft the initial structure of `MazeGenerator` (Kruskal's algorithm, union-find, BFS solver) and the terminal ASCII display logic.
- All AI-generated code was subsequently reviewed line-by-line, with the reasoning behind each function (bitmask wall encoding, union-find path compression, why BFS over DFS for solving, etc.) explained and verified individually.
- Several real bugs were found and fixed during this review: a typo that silently disabled the corridor-width check, a comma that broke a bounds check, an unpopulated helper module, and others -- each traced to its root cause and fixed with an understanding of why it broke, not just that it did.
- Architectural changes made deliberately during review, not part of the original generation: separating the "42" pattern out of the reusable engine into a generic `reserved_cells` mechanism plus a project-specific `watermark.py`; splitting terminal display code into its own `display.py`; adding the corridor-width, loop-count, and dead-end-reduction guarantees.
- Known limitations: dead-end reduction and loop guarantees are best-effort within a bounded number of attempts, not formally proven for every possible grid size/seed combination.
