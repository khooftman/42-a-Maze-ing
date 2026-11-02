*This project has been created as part of the 42 curriculum by khooftma, jpolania.*

# A-Maze-ing - Maze Generator

## Description

A-Maze-ing is a Python maze generator with an interactive terminal display. It reads a configuration file, generates a maze, writes it to a file using a hexadecimal wall encoding, and displays it with the entry, the exit and the shortest path.

It supports two modes:

* **`PERFECT=True`**: a perfect maze, with exactly one path between the entry and the exit (no loops).
* **`PERFECT=False`** (default): a board usable by a Pac-Man-like game. It is fully connected, has open corners and an open centre, offers at least two independent routes, and keeps dead-ends rare.

Both modes embed a visible "42" pattern made of fully closed cells (omitted with an error message if the maze is too small), and never contain open areas larger than 2 cells wide.

The generation logic lives in a standalone, reusable class, `MazeGenerator`, packaged as `mazegen`.

## Instructions

### Prerequisites

* Python 3.10 or later
* `make`

### Installation

```bash
make install
```

This creates a virtual environment (`venv/`), installs the tools and installs the `mazegen` package in it.

### Execution

```bash
make run
```

or, with the virtual environment activated (`source venv/bin/activate`):

```bash
python3 a_maze_ing.py config.txt
```

### Makefile rules

| Rule | Description |
|------|-------------|
| `make install` | Create the virtual environment and install dependencies |
| `make run` | Run the program with `config.txt` |
| `make debug` | Run the program under `pdb` |
| `make lint` | Run `flake8 .` and `mypy` with the flags required by the subject |
| `make lint-strict` | Run `flake8 .` and `mypy` with the strict flags, optional rule suggested by the subject |
| `make build` | Build the `mazegen` package and copy the `.whl` to the repository root |
| `make clean` | Remove caches and temporary files |

### Interactive controls

After the maze is displayed, the menu offers:

1. Regenerate maze
2. Show/Hide the shortest path
3. Rotate the wall colours
4. Change '42' colour
5. Quit

## Configuration file format

The configuration file contains one `KEY=VALUE` pair per line. Lines starting with `#` are comments and are ignored. Comments must be on their own line. [VERIFY: remove this sentence if your parser also strips inline comments]

| Key | Required | Description | Example |
|-----|----------|-------------|---------|
| `WIDTH` | yes | Maze width in cells | `WIDTH=20` |
| `HEIGHT` | yes | Maze height in cells | `HEIGHT=15` |
| `ENTRY` | yes | Entry coordinates (x,y) | `ENTRY=0,0` |
| `EXIT` | yes | Exit coordinates (x,y), different from the entry | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | Output filename | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` for a perfect maze, `False` for a multi-route board | `PERFECT=True` |
| `SEED` | no | Integer seed for reproducible mazes [VERIFY: key name and default] | `SEED=42` |

Example:

```ini
# Default configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

Invalid configurations (missing file, missing key, bad syntax, non-integer values, coordinates out of bounds, entry equal to exit) produce a clear error message and never a crash.

### Output file format

One hexadecimal digit per cell, one row per line. Each bit says whether a wall is closed: bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West. After an empty line come three lines: the entry coordinates, the exit coordinates, and the shortest path from entry to exit using `N`, `E`, `S`, `W`.

## Algorithm

* **Algorithm:** Generates a perfect maze using Randomized Kruskal's algorithm.
* **Why:** [VERIFY: your real reasons, e.g. it produces a spanning tree, which is exactly a perfect maze, and it is simple to seed and to test]
* **Non-perfect mode:** [VERIFY: explain how you extend the perfect maze: which walls you remove, how you guarantee at least two independent routes, open corners and centre, no 3x3 open areas, and how you remove dead-ends]
* **Shortest path:** [VERIFY: e.g. breadth-first search from the entry to the exit]
* **"42" pattern:** [VERIFY: how the fully closed cells are placed and excluded from the generation]

## Reusable code: `mazegen`

The generator is a single class, `MazeGenerator`, in the standalone `mazegen` package (`src/mazegen/`). It does not depend on the display or the configuration parser.

### Installing

A built package (`mazegen-1.0.0-py3-none-any.whl`) is at the root of this repository:

```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

To rebuild it from the sources, in a virtual environment:

```bash
make build
```

### Basic usage

[VERIFY: all names and signatures below must match your code]

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, seed=42, perfect=True)
gen.generate()

grid = gen.grid        # the maze structure
path = gen.solve()     # shortest path from entry to exit, e.g. ["E", "S", "S"]
```

### Custom parameters

[VERIFY: list the real constructor parameters, for example:]

* `width`, `height`: size of the maze in cells
* `seed`: integer seed, the same seed always gives the same maze
* `perfect`: `True` for a perfect maze, `False` for the multi-route board
* `entry`, `exit`: coordinates as `(x, y)`

### Accessing the result

[VERIFY: describe the real structure, for example:]

* `gen.grid`: [what it contains, e.g. a 2D list where each cell is a 4-bit integer: N=1, E=2, S=4, W=8]
* `gen.solve()`: returns the shortest path as a list of `"N"`, `"E"`, `"S"`, `"W"`

The structure returned by the module is not necessarily the same format as the output file.

## Project management

### Roles

* **khooftma:** [VERIFY: your real role, e.g. `MazeGenerator` engine, generation algorithms, wall encoding, packaging]
* **jpolania:** [VERIFY: your real role, e.g. configuration parser, error handling, terminal display and interactions]

### Planning and how it evolved

* **Anticipated planning:** [VERIFY: what you planned at the start and in which order]
* **How it evolved:** [VERIFY: what changed and why]

### What worked well and what could be improved

* **Worked well:** [VERIFY]
* **Could be improved:** [VERIFY]

### Tools used

* `git` for version control
* `flake8` for style checking and `mypy` for static type checking
* `build` and `setuptools` for the `mazegen` package
* [VERIFY: add any other tool you really used, e.g. pytest, a debugger]

## Resources

* [Maze generation algorithms (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
* [Python Packaging User Guide](https://packaging.python.org/)
* [PEP 257: Docstring conventions](https://peps.python.org/pep-0257/)
* [flake8 documentation](https://flake8.pycqa.org/)
* [mypy documentation](https://mypy.readthedocs.io/)

### Use of AI

[VERIFY: keep this section truthful and specific. Say for which tasks and which parts of the project AI was used, and that you reviewed and understood everything. Example: "AI was used to discuss the structure of the Makefile and the packaging, to review error handling ideas, and to explain mypy errors. The generation algorithms and the display were written and tested by the team."]