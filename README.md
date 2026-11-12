*This project has been created as part of the 42 curriculum by khooftma, jpolania.*

# A-Maze-ing - Maze Generator

## Description

A-Maze-ing is a Python maze generator with an interactive terminal display. It reads a configuration file, generates a maze, writes it to a file using a hexadecimal wall encoding, and displays it in the terminal with the entry, the exit and the shortest path.

It supports two modes:

* **`PERFECT=True`**: a perfect maze, with exactly one path between any two cells (no loops).
* **`PERFECT=False`**: a board usable by a Pac-Man-like game. It is fully connected, offers many independent routes (loops), keeps the corners open, and keeps dead-ends rare (about two per maze in our tests).

Both modes embed a visible "42" pattern made of fully closed cells, and never contain an open area larger than 2 cells wide (no 3x3 open block). If the grid is too small for the pattern (smaller than 7x5), the pattern is skipped and a warning is printed.

The generation logic lives in a standalone, reusable class, `MazeGenerator`, packaged as `mazegen`.

## Instructions

### Prerequisites

* Python 3.10 or later
* `make`

### Installation

```bash
make install
```

This creates a virtual environment (`venv/`), installs the tools (`build`, `flake8`, `mypy`, `pytest`) and installs the `mazegen` package in it in editable mode.

### Execution

```bash
make run
```

or, with the virtual environment activated (`source venv/bin/activate`):

```bash
python3 a_maze_ing.py config.txt
```

The program takes exactly one argument: the path to the configuration file. Any error (missing file, bad syntax, impossible parameters, ...) is reported with a clear message and exit code 1, never with a traceback.

### Makefile rules

| Rule | Description |
|------|-------------|
| `make install` | Create the virtual environment and install dependencies |
| `make run` | Run the program with `config.txt` |
| `make debug` | Run the program under `pdb` |
| `make lint` | Run `flake8` and `mypy` with the flags required by the subject |
| `make lint-strict` | Run `flake8` and `mypy --strict` (optional rule) |
| `make build` | Build the `mazegen` package and copy the `.whl` to the repository root |
| `make clean` | Remove the virtual environment, caches, build artifacts and the `.whl` at the root |

> **Note:** `make clean` also deletes the `mazegen-*.whl` at the root. Run `make build` again afterwards.

### Interactive controls

After the maze is displayed, the menu offers:

1. Regenerate maze (with a `SEED`, the seed is incremented by one each time, so a session is reproducible but every maze is different)
2. Show/Hide the shortest path
3. Rotate the wall colours (blue, red, green)
4. Change the '42' colour (yellow, red, green)
5. Quit

The entry is drawn as a blue block, the exit as a red block and the shortest path in green.

## Configuration file format

The configuration file contains one `KEY=VALUE` pair per line. Keys are case-sensitive; spaces around the key and the value are ignored. Blank lines and lines starting with `#` are comments and are ignored. Comments must be on their own line (a trailing `# ...` after a value is **not** stripped and makes the value invalid). Unknown keys are ignored.

| Key | Required | Description | Example |
|-----|----------|-------------|---------|
| `WIDTH` | yes | Maze width in cells (integer, minimum 3) | `WIDTH=20` |
| `HEIGHT` | yes | Maze height in cells (integer, minimum 3) | `HEIGHT=15` |
| `ENTRY` | yes | Entry coordinates `x,y`, inside the maze | `ENTRY=0,0` |
| `EXIT` | yes | Exit coordinates `x,y`, inside the maze and different from the entry | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | Output filename | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` for a perfect maze; any other value (e.g. `False`) for the multi-route board. Case-insensitive | `PERFECT=False` |
| `SEED` | no | Integer seed for reproducible mazes. If absent, every run gives a different maze | `SEED=42` |

The default configuration file shipped in this repository (`config.txt`):

```ini
# Configuration A-Maze-ing
WIDTH=10
HEIGHT=10
ENTRY=1,0
EXIT=6,9
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

Invalid configurations (missing file, line without `=`, missing mandatory key, non-integer values, coordinates out of bounds, entry equal to exit, maze smaller than 3x3) produce a clear error message and never a crash.

### Output file format

One hexadecimal digit per cell, one row per line. Each bit says whether a wall is closed (`1`) or open (`0`):

| Bit | Direction |
|-----|-----------|
| 0 (LSB) | North |
| 1 | East |
| 2 | South |
| 3 | West |

For example `A` (`1010`) means the East and West walls are closed. The encoding is coherent: a wall shared by two cells is encoded identically on both sides, and the outer border is always closed.

After an empty line come three lines: the entry coordinates, the exit coordinates, and the shortest path from entry to exit using `N`, `E`, `S`, `W`. All lines end with `\n`. The file is written once, when the program starts; regenerating a maze from the menu only updates the display.

## Algorithm

* **Algorithm:** Randomized Kruskal's algorithm, using a union-find (disjoint-set) structure.
* **Why:** a perfect maze is exactly a spanning tree of the grid, and Kruskal builds one directly: every wall is a candidate edge, edges are shuffled, and a wall is removed only if it joins two cells that are not connected yet. This guarantees full connectivity and no loops by construction, with no need for a separate validity check afterwards. It is also simple to seed (`random.seed`) and to test, and it gives a more uniform, less "long corridor" look than a recursive backtracker.

* **How the alternatives compare:**

  1. Recursive backtracker (DFS): long, winding corridors with few branches. It looks nice, but it’s recursion-heavy and handling the 42 means skipping cells during the walk.
  2. Prim’s: many short branches and dead ends. It’s simple, but the texture is more “bushy”.
  3. Wilson’s / Aldous-Broder: unbiased (uniformly random spanning trees) but slower and more complex, with little benefit here.
  4. Eller’s / Hunt-and-kill: efficient or interesting in specific cases, but harder to explain and to adapt to reserved cells.

* **Non-perfect mode (`PERFECT=False`):** the board starts from a perfect maze, which guarantees full connectivity, and is then transformed in four steps:
  1. The four corners and the centre are opened (their walls towards in-bounds, non-reserved neighbours are removed). If the centre cell happens to be part of the "42" pattern (this depends on the grid parity), it stays closed.
  2. About `WIDTH x HEIGHT / 10` extra walls (at least 2) are broken at random to create loops. Each break is tested: if it creates a 3x3 open block, it is undone.
  3. A dead-end reduction pass (up to 3 sweeps) gives every dead-end cell a second exit, again rejecting any break that creates a 3x3 open block.
  4. Because the base is a spanning tree and many walls are then removed, the board has many independent routes between any two points.
* **Shortest path:** breadth-first search from the entry, moving through open walls only, never entering the "42" cells. BFS explores level by level, so the first time it reaches the exit the path is a shortest one.
* **"42" pattern:** a fixed list of 18 cell offsets drawing a "4" and a "2" (7 columns x 5 rows), centred in the grid. These cells are passed to the generator as `reserved_cells`: the generator never opens a wall towards them, so they stay fully closed (value `F`) and are drawn as a coloured block. Offsets falling on the entry or exit are skipped, so the pattern never swallows them. This logic lives in `watermark.py`, outside the reusable package.

## Reusable code: `mazegen`

The generator is a single class, `MazeGenerator`, in the standalone `mazegen` package (`src/mazegen/`). It depends on nothing but the standard library, and knows nothing about the display, the configuration parser or the "42" pattern: the pattern is injected through the generic `reserved_cells` parameter. Everything else (`a_maze_ing.py`, `display.py`, `watermark.py`) is specific to this project.

### Installing

A built package (`mazegen-1.0.0-py3-none-any.whl`) is at the root of this repository:

```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

To rebuild it from the sources, in a virtual environment (Python 3.10+):

```bash
make build
```

which is equivalent to `pip install build && python3 -m build`; the `.whl` and `.tar.gz` are created in `dist/` and the `.whl` is copied to the root. The package is described in `pyproject.toml` and licensed under the GNU General Public License v3.0 (`LICENSE`), which allows reuse and distribution by later projects as long as derivative works are also released under the GPL.

### Basic usage

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit_node=(19, 14), seed=42)
gen.generate(perfect=True)

grid = gen.grid        # the maze structure
path = gen.solve()     # shortest path from entry to exit, e.g. ["E", "E", "E", "S", ...]
```

### Custom parameters

Constructor `MazeGenerator(width, height, entry, exit_node, seed=None, reserved_cells=None)`:

* `width`, `height`: size of the maze in cells (each at least 3)
* `entry`, `exit_node`: coordinates as `(x, y)`, inside the maze and different from each other
* `seed`: optional integer. The same seed and parameters always give the same maze. `None` gives a different maze every time
* `reserved_cells`: optional set of `(x, y)` cells the generator never opens a wall towards (they stay fully closed). The entry and exit are always removed from this set

`generate(perfect=True)` builds (or rebuilds) the maze: `True` for a perfect maze, `False` for the multi-route Pac-Man-style board. Calling it again resets the grid and, if a seed was given, reseeds the generator.

Invalid parameters raise a `ValueError` with a clear message.

### Accessing the result

* `gen.grid`: a list of rows, `gen.grid[y][x]` being a 4-bit integer for the cell `(x, y)`: bit 0 = North (1), bit 1 = East (2), bit 2 = South (4), bit 3 = West (8); a set bit means the wall is closed. `15` is a fully closed cell, `0` a cell open on all sides. This is the same bit layout as the output file, but the module returns integers, not hex text.
* `gen.solve()`: the shortest path from `entry` to `exit` as a list of `"N"`, `"E"`, `"S"`, `"W"` (empty if there is no path)
* `gen.width`, `gen.height`, `gen.entry`, `gen.exit`, `gen.seed`, `gen.reserved_cells`: the parameters in use

The structure returned by the module is not necessarily the same format as the output file: `write_hex_output` in `a_maze_ing.py` shows how to convert it (`f"{cell:X}"` per cell).

## Documentation of the Reusable module (MAZEGEN.md)

A reusable maze generator. It builds perfect mazes (one path between any
two cells) or Pac-Man-style boards (fully connected, with loops and very
few dead ends), reproducibly from a seed, and can solve them.
Requires Python 3.10+ and has no dependencies.

### Installation

    pip install mazegen-1.0.0-py3-none-any.whl

### Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit_node=(19, 14))
gen.generate()           # perfect maze by default
print(gen.solve())       # e.g. ['E', 'E', 'S', ...]
```

### Custom parameters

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

### Accessing the structure and a solution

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

## Project management

### Roles

* **khooftma (Koen), core engine and architecture:** designed the overall project framework and owned the reusable generation engine (`MazeGenerator` in the `mazegen` package). This covers the maze generation algorithms (perfect and Pac-Man-style modes), the wall encoding, the dead-end reduction, the breadth-first-search solver and the packaging of the module.
* **jpolania (Juan), input handling and presentation layer:** owned the configuration file parsing and validation (including error handling) and the visualisation: the terminal rendering of the maze and the interactive menu (regeneration, path toggle, colour options).
* **Shared responsibilities:** integration in the main program `a_maze_ing.py`, debugging, testing and code review of each other's work.

### Planning and how it evolved

* **Planning:** the project was organised in three successive phases:
  1. **Foundation:** khooftma built the overall framework and the core generator.
  2. **Visualisation:** jpolania joined the development more actively to implement the parsing and the terminal visualisation on top of that foundation.
  3. **Quality assurance and delivery:** testing, peer review, debugging and preparation of the submission (linting, packaging, documentation).
* **How it evolved:** the project largely followed the initial plan: the three phases were carried out in the order foreseen, with no major change of direction.

### What worked well and what could be improved

* **Worked well:**
  * Keeping the generator independent from the rest: the "42" pattern, the parser and the display can change without touching `mazegen`.
  * Building the non-perfect board on top of a perfect maze: connectivity is guaranteed from the start.
  * Our checks on 40 seeds per size (10x10, 20x15, 30x30) found a coherent wall encoding, a connected maze, no 3x3 open block and a reproducible result for a given seed, in both modes.
* **Could be improved:**
  * The board can contain about two dead-ends in not-perfect mode; a stricter pass would remove them (bonus: a board with no dead-end at all).
  * Entry / Exit can now cover 42 pattern. It could have a warning message.
  * The configuration parser does not support trailing comments, and the output file is not rewritten when the maze is regenerated from the menu.
  * No MiniLibX display and no automated unit tests yet.

### Tools used

* `git` for version control
* `make` and a Python virtual environment (`venv`)
* `flake8` for style checking and `mypy` for static type checking
* `build` and `setuptools` for the `mazegen` package
* `pdb` for debugging (`make debug`)

## License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0-only). See the [LICENSE](LICENSE) file for the full text.

## Resources

* [Maze generation algorithms (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
* [Kruskal's algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Kruskal%27s_algorithm)
* [Disjoint-set data structure (Wikipedia)](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
* [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
* [Python Packaging User Guide](https://packaging.python.org/)
* [PEP 257: Docstring conventions](https://peps.python.org/pep-0257/)
* [flake8 documentation](https://flake8.pycqa.org/)
* [mypy documentation](https://mypy.readthedocs.io/)

### Use of AI

AI was used as a support tool, not as a replacement for our own work:

* **Choice of algorithms:** to compare maze generation algorithms (Kruskal, Prim, recursive backtracker, ...) and to decide which ones suited a perfect maze and a Pac-Man-style board.
* **Project structure:** as a coach, to help organise the project (separation between the reusable `mazegen` package and the project-specific code, planning, Makefile and packaging).
* **Documentation:** to help improve and complete this README against the requirements of the subject.
* **Review and defense preparation:** to review all the files of the project and prepare for the peer evaluation.

All AI-generated suggestions were reviewed, tested and discussed between us before being kept, and we can explain every part of the project.