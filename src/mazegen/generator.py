import random
from typing import Dict, List, Tuple, Set, Optional


class MazeGenerator:
    """Generates perfect mazes or Pac-Man style board with seed
    reproducibility.

    A "perfect" maze has exactly one path between any two cells (no loops).
    A "Pac-Man" style maze is fully connected, has open corners/center, and
    contains at least two independent routes (loops) with few dead ends.

    Optionally, a set of `reserved_cells` can be supplied: cells the
    generator will never open a path through, useful for embedding a fixed
    shape or obstacle.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: Tuple[int, int],
        exit_node: Tuple[int, int],
        seed: Optional[int] = None,
        reserved_cells: Optional[Set[Tuple[int, int]]] = None,
    ) -> None:
        """Initializes an empty (fully-walled) maze grid.

        Args:
            width: Number of cells wide. Must be at least 3.
            height: Number of cells tall. Must be at least 3.
            entry: (x, y) coordinates of the entry cell.
            exit_node: (x, y) coordinates of the exit cell.
            Must differ from entry.
            seed: Optional integer seed for reproducible generation. If None,
                generation is non-deterministic.
            reserved_cells: Optional set of (x, y) coordinates the generator
                must never open a path through. Entry and exit are always
                excluded from this set, even if passed in.

        Raises:
            ValueError: If width/height are too small, entry/exit are out of
                bounds, or entry equals exit.
        """
        if width < 3 or height < 3:
            raise ValueError("Maze dimensions must be at least 3x3.")
        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError("Entry coordinates out of bounds.")
        if not (0 <= exit_node[0] < width and 0 <= exit_node[1] < height):
            raise ValueError("Exit coordinates out of bounds.")
        if entry == exit_node:
            raise ValueError("Entry and Exit must be distinct cells.")

        reserved = reserved_cells or set()
        errors: List[str] = []
        if entry in reserved:
            errors.append(
                f"ENTRY {entry} is inside a reserved pattern. "
                "Try with different coordinates."
            )
        if exit_node in reserved:
            errors.append(
                f"EXIT {exit_node} is inside a reserved pattern. "
                "Try with different coordinates."
            )
        if errors:
            raise ValueError("\n".join(errors))

        self.width: int = width
        self.height: int = height
        self.entry: Tuple[int, int] = entry
        self.exit: Tuple[int, int] = exit_node
        self.seed: Optional[int] = seed

        self.reserved_cells: Set[Tuple[int, int]] = set(
            reserved) if reserved_cells else set()

        self.grid: List[List[int]] = [
            [15 for _ in range(width)] for _ in range(height)]

    def generate(self, perfect: bool = True) -> None:
        """Builds (or rebuilds) the maze from scratch.

        Args:
            perfect: If True, generates a perfect maze (single path, no
                loops). If False, generates a Pac-Man-style board (looped,
                open corners/center, minimized dead ends).
        """
        if self.seed is not None:
            random.seed(self.seed)

        self.grid = [[15 for _ in range(self.width)]
                     for _ in range(self.height)]
        if perfect:
            self._generate_perfect()
        else:
            self._generate_pacman()

    def _generate_perfect(self) -> None:
        """Generates a perfect maze using Randomized Kruskal's algorithm.

        Every wall between adjacent cells is treated as a candidate edge.
        Edges are shuffled and processed one at a time, using a union-find
        (disjoint-set) structure to track connectivity: a wall is only
        removed if the two cells it separates are not already connected.
        The result is a spanning tree of the grid: exactly one path between
        any two cells, no loops. Cells in `reserved_cells` are never
        connected to their neighbors.
        """
        parent: Dict[Tuple[int, int], Tuple[int, int]] = {}

        def find(grid_node: Tuple[int, int]) -> Tuple[int, int]:
            """Finds the root of grid_node's set, with path compression."""
            if parent[grid_node] == grid_node:
                return grid_node
            parent[grid_node] = find(parent[grid_node])
            return parent[grid_node]

        def union(node1: Tuple[int, int], node2: Tuple[int, int]) -> None:
            """Merges the sets containing node1 and node2."""
            root1 = find(node1)
            root2 = find(node2)
            parent[root1] = root2

        edges: List[Tuple[Tuple[int, int], Tuple[int, int], str]] = []
        for y in range(self.height):
            for x in range(self.width):
                cell = (x, y)
                if cell in self.reserved_cells:
                    continue
                parent[(x, y)] = (x, y)
                if x < self.width - 1:
                    edges.append(((x, y), (x + 1, y), "E"))
                if y < self.height - 1:
                    edges.append(((x, y), (x, y + 1), "S"))

        random.shuffle(edges)

        for node1, node2, direction in edges:
            if node1 in self.reserved_cells or node2 in self.reserved_cells:
                continue

            if find(node1) != find(node2):
                union(node1, node2)
                self._break_wall(node1[0], node1[1], direction)

    def _generate_pacman(self) -> None:
        """Generates a fully connected Pac-Man-style maze.

        Starts from a perfect maze (guaranteeing full connectivity), forces
        the four corners and the center cell open, adds a batch of random
        extra loops (rejecting any that would create a corridor wider than
        2 cells), then runs a dead-end reduction pass so dead ends stay
        rare rather than eliminated entirely.
        """
        self._generate_perfect()

        corners = [
            (0, 0), (self.width - 1, 0),
            (0, self.height - 1), (self.width - 1, self.height - 1)
        ]
        center = (self.width // 2, self.height // 2)

        for cx, cy in corners + [center]:
            for d in ["N", "E", "S", "W"]:
                nx, ny = self._get_neighbor(cx, cy, d)
                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue
                if (
                    (cx, cy) in self.reserved_cells
                    or (nx, ny) in self.reserved_cells
                ):
                    continue
                self._break_wall(cx, cy, d)
        self._close_open_blocks()

        extra_breaks = 0
        attempts = 0
        target_breaks = max(2, (self.width * self.height) // 10)
        max_attempts = self.width * self.height * 5

        while extra_breaks < target_breaks and attempts < max_attempts:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            direction = random.choice(["N", "E", "S", "W"])

            nx, ny = self._get_neighbor(x, y, direction)
            if (
                (x, y) in self.reserved_cells
                or (nx, ny) in self.reserved_cells
            ):
                attempts += 1
                continue

            if self._has_wall(x, y, direction):
                self._break_wall(x, y, direction)
                if self._creates_large_opening(x, y):
                    self._restore_wall(x, y, direction)
                else:
                    extra_breaks += 1
            attempts += 1

        self._reduce_dead_ends()

    def _break_wall(self, x: int, y: int, direction: str) -> None:
        """Removes the wall between cell (x, y) and its neighbor in
        `direction`.

        Clears the matching bit on both sides of the shared wall (e.g.
        breaking North on this cell also clears South on the neighbor).

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: One of "N", "E", "S", "W".
        """
        nx, ny = self._get_neighbor(x, y, direction)
        if direction == "N":
            self.grid[y][x] &= ~1
            self.grid[ny][nx] &= ~4
        elif direction == "E":
            self.grid[y][x] &= ~2
            self.grid[ny][nx] &= ~8
        elif direction == "S":
            self.grid[y][x] &= ~4
            self.grid[ny][nx] &= ~1
        elif direction == "W":
            self.grid[y][x] &= ~8
            self.grid[ny][nx] &= ~2

    def _restore_wall(self, x: int, y: int, direction: str) -> None:
        """Re-adds the wall between cell (x, y) and its neighbor in
        `direction`.

        The inverse of `_break_wall`: sets the matching bit on both sides
        of the shared wall instead of clearing it. Used to undo a candidate
        wall break that turned out to violate a maze-validity rule.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: One of "N", "E", "S", "W".
        """
        nx, ny = self._get_neighbor(x, y, direction)
        if direction == "N":
            self.grid[y][x] |= 1
            self.grid[ny][nx] |= 4
        elif direction == "E":
            self.grid[y][x] |= 2
            self.grid[ny][nx] |= 8
        elif direction == "S":
            self.grid[y][x] |= 4
            self.grid[ny][nx] |= 1
        elif direction == "W":
            self.grid[y][x] |= 8
            self.grid[ny][nx] |= 2

    def _has_wall(self, x: int, y: int, direction: str) -> bool:
        """Checks whether cell (x, y) has a wall in `direction`.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: One of "N", "E", "S", "W".

        Returns:
            True if that wall is present (closed), False if open.
        """
        if direction == "N":
            return bool(self.grid[y][x] & 1)
        if direction == "E":
            return bool(self.grid[y][x] & 2)
        if direction == "S":
            return bool(self.grid[y][x] & 4)
        if direction == "W":
            return bool(self.grid[y][x] & 8)
        return False

    def _get_neighbor(self, x: int, y: int, direction: str) -> Tuple[int, int]:
        """Returns the (x, y) coordinates one step from (x, y) in `direction`.

        Does not check grid bounds; callers are responsible for validating
        the result before indexing into `grid`.

        Args:
            x: Column of the starting cell.
            y: Row of the starting cell.
            direction: One of "N", "E", "S", "W".

        Returns:
            The neighboring (x, y) coordinate pair.
        """
        if direction == "N":
            return x, y - 1
        if direction == "E":
            return x + 1, y
        if direction == "S":
            return x, y + 1
        if direction == "W":
            return x - 1, y
        return x, y

    def _creates_large_opening(self, x: int, y: int) -> bool:
        """Checks if breaking a wall touching (x, y) forms a 3x3+ open area.

        Scans every possible 3x3 window that could contain (x, y) and
        checks each with `_is_block_fully_open`. Used to reject random wall
        breaks that would violate the "no corridor wider than 2 cells" rule.

        Args:
            x: Column of the cell just modified.
            y: Row of the cell just modified.

        Returns:
            True if any 3x3 window containing (x, y) is fully open.
        """
        for top in range(y - 2, y + 1):
            for left in range(x - 2, x + 1):
                if not (
                    0 <= top and top + 2 < self.height
                    and 0 <= left and left + 2 < self.width
                ):
                    continue
                if self._is_block_fully_open(left, top):
                    return True
        return False

    def _is_block_fully_open(self, left: int, top: int) -> bool:
        """Checks whether the 3x3 block starting at (left, top) has no
        internal walls.

        Args:
            left: Column of the block's top-left cell.
            top: Row of the block's top-left cell.

        Returns:
            True if every wall strictly inside the 3x3 block is open.
        """
        for by in range(top, top + 3):
            for bx in range(left, left + 3):
                if bx < left + 2 and self._has_wall(bx, by, "E"):
                    return False
                if by < top + 2 and self._has_wall(bx, by, "S"):
                    return False
        return True

    def _find_dead_ends(self) -> List[Tuple[int, int]]:
        """Finds every non-reserved cell with exactly one open direction.

        Returns:
            A list of (x, y) coordinates for each dead-end cell.
        """
        dead_ends = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.reserved_cells:
                    continue
                open_dirs = sum(
                    1 for d in ["N", "E", "S", "W"]
                    if not self._has_wall(x, y, d)
                )
                if open_dirs == 1:
                    dead_ends.append((x, y))
        return dead_ends

    def _reduce_dead_ends(self, max_passes: int = 3) -> None:
        """Gives most dead-end cells a second exit, without widening corridors.

        For each dead end found, tries each of its closed walls in turn,
        breaking the first one that doesn't create a 3x3+ open area. Runs
        multiple passes since a wall rejected in one pass may become
        viable once other nearby dead ends have been resolved. Does not
        guarantee zero dead ends remain, only that they become rare.

        Args:
            max_passes: Maximum number of full sweeps over all dead ends.
        """
        for _ in range(max_passes):
            dead_ends = self._find_dead_ends()
            if not dead_ends:
                break
            for (x, y) in dead_ends:
                for d in ["N", "E", "S", "W"]:
                    if not self._has_wall(x, y, d):
                        continue
                    nx, ny = self._get_neighbor(x, y, d)
                    if not (0 <= nx < self.width and 0 <= ny < self.height):
                        continue
                    if ((x, y) in self.reserved_cells
                            or (nx, ny) in self.reserved_cells):
                        continue
                    self._break_wall(x, y, d)
                    if self._creates_large_opening(x, y):
                        self._restore_wall(x, y, d)
                        continue
                    break

    def _close_open_blocks(self) -> None:
        """Restores one wall around the middle cell of every
        fully open 3x3 block, so corner and boarders are never
        the ones to close"""
        for top in range(self.height - 2):
            for left in range(self.width - 2):
                if self._is_block_fully_open(left, top):
                    direction = random.choice(["N", "E", "S", "W"])
                    self._restore_wall(left + 1, top + 1, direction)

    def solve(self) -> List[str]:
        """Finds the shortest path from entry to exit using breadth-first
        search.

        BFS explores the maze level by level, so the first time it reaches
        `self.exit`, that path is guaranteed to be shortest by move count.
        Reserved cells are never entered.

        Returns:
            A list of moves ("N", "E", "S", "W") from entry to exit, in
            order. Empty if no path exists.
        """
        queue: List[Tuple[Tuple[int, int], List[str]]] = [(self.entry, [])]
        visited_nodes: Set[Tuple[int, int]] = {self.entry}

        while queue:
            (cx, cy), path = queue.pop(0)
            if (cx, cy) == self.exit:
                return path

            for d in ["N", "E", "S", "W"]:
                if not self._has_wall(cx, cy, d):
                    nx, ny = self._get_neighbor(cx, cy, d)
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        if ((nx, ny) not in visited_nodes
                                and (nx, ny) not in self.reserved_cells):
                            visited_nodes.add((nx, ny))
                            queue.append(((nx, ny), path + [d]))
        return []
