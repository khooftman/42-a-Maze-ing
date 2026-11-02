# A-Maze-ing - Maze Generator

*This project has been created as part of the 42 curriculum by khooftma, jpolania.*

## Description
A-Maze-ing is a flexible, extensible Python-based maze generation and visualization application. The project features a customizable generation engine capable of creating both standard "perfect" mazes (with a single unique path from entrance to exit using spanning tree algorithms) and fully-connected, braided boards tailored for Pac-Man-style arcade games. It includes a custom "42" watermark embedding mechanism and an interactive, color-customizable ANSI terminal user interface.

## Instructions

### Prerequisites
* Python 3.10 or later
* `make` utility

### Installation
Install all required project dependencies using the provided automated Makefile rule:
```bash
make install
```

### Execution
Run the main program by supplying a valid text configuration file as its single argument:
```bash
python3 a_maze_ing.py config.txt
```
Alternatively, you can run the interpreter workflow wrapper built directly into the project lifecycle:
```bash
make run
```

### Development & Maintenance Tasks
* **Linting:** Validate standard code conformity (`flake8` compliance and strict typing via `mypy`):
  ```bash
  make lint
  ```
* **Debugging:** Launch the main execution sequence hooked into Python's interactive debugger (`pdb`):
  ```bash
  make debug
  ```
* **Cleanup:** Purge build targets, operational caches (`__pycache__`), and temporary state files:
  ```bash
  make clean
  ```

## Configuration File Format
The program reads operational settings from a key-value text configuration file containing one `KEY=VALUE` definition per line. Hash symbols (`#`) mark lines as comments, which are gracefully ignored during the configuration parse lifecycle.

The mandatory keys required for structural generation are:
```ini
WIDTH=20          # Total number of cells horizontally
HEIGHT=15         # Total number of cells vertically
ENTRY=0,0         # (x,y) input starting point bounded within the grid
EXIT=19,14        # (x,y) final target destination point bounded within the grid
OUTPUT_FILE=maze.txt # Destination file for hexadecimal wall state encoding
PERFECT=True      # True triggers perfect maze generation; False provisions a multi-route board
```

## Reusable Components & Packaging
The underlying generation infrastructure is built completely decoupled from visual and parsing layers to meet strict architectural reuse standards. 

* **What is reusable:** The core `MazeGenerator` engine class, encapsulated cleanly inside its standalone code logic block. It manages grid graph data structures, maze traversal algorithms, bitwise wall isolation boundaries, and validation properties.
* **How to use it:** The engine exposes structured API properties (`gen.width`, `gen.grid`) and standard callable processing hooks (`gen.generate()`, `gen.solve()`) which communicate state independently of rendering systems.
* **Distribution Package:** Ready-to-install distributions (`.whl` / `.tar.gz`) are built dynamically from core source specifications using Python package wrappers. The generation workspace exposes an independent file artifact structural blueprint named `mazegen-*` placed explicitly at the workspace root alongside a designated `LICENSE.md` allowing seamless cross-project installation via `pip`.

## Technical Choices & Algorithms
* **Algorithm Choice:** Randomized Prim's Algorithm / Recursive Backtracking Spanning Tree.
* **Rationale:** Graph spanning trees match the mathematical rules of perfect mazes natively, avoiding loop defects and isolating exact node coordinates effectively. For non-perfect playable paths, removing explicit wall boundaries upon established spanning structures provides immediate braided configurations without fracturing basic reachability requirements.

## Resources
* Graph Theory and Spanning Tree Specifications (Kruskal's & Prim's implementations).
* PEP 257 Docstring conventions and automated validation architectures.
* **AI Usage Statement:** Artificial Intelligence was consulted exclusively to explore boilerplate test setups, review isolated algorithms, and assist in designing the bitwise lookup matrix mappings for the multi-directional junction drawing rendering loop.

## Team and Project Management

### Roles & Responsibilities
* **khooftma:** Core Software Engineer. Responsible for architecting the `MazeGenerator` engine class, implementing graph traversal state machines, handling hexadecimal bitwise boundary representations, and mapping structural routing algorithms.
* **jpolania:** Systems & Interface Engineer. Responsible for programming the terminal parsing engines, constructing text configuration file error wrappers, managing cross-module data streams, and building the interactive ANSI display rendering loop.

### Project Lifecycle Evolution
* **Anticipated Planning:** The team initially scheduled concurrent modules where parsing and algorithmic generation would evolve completely hand-in-hand.
* **Actual Evolution:** To maintain decoupling boundaries, the pipeline shifted to prioritize building a rigid `MazeGenerator` abstract framework with dummy cells first. Once the API layers were locked down, the terminal interface and config parser modules were seamlessly integrated on top without breaking working structures.

### Evaluation Reflections
* **Successes:** The clear division of labor kept modules highly isolated, passing strict automated compilation passes cleanly. 
* **Improvements:** Earlier integration syncs between parsing types and generator object types could have reduced initial pipeline type mismatches under `mypy`.
* **Tools Utilized:** `git` for distributed source versioning control, `flake8` for clean syntax linting, and `mypy` for static type checking boundaries.
