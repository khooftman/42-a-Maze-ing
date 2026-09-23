import random
from typing import Dict, List, Tuple, Set, Optional


class MazeGenerator:
    """ Generates perfect mazes or Pac-Man style boards with seed reproducibility."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Tuple[int, int],
        exit_node: Tuple[int, int],
        seed: Optional[int] = None,
        reserved_cells: Optional[Set[Tuple[int, int]]] = None,
    ) -> None:
        if width < 3 or height < 3:
            raise ValueError("Maze dimensions must be at least 3x3.")
        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError("Entry coordinates out of bounds.")
        if not (0 <= exit_node[0] < width and 0 <= exit_node[1] < height):
            raise ValueError("Exit coordinates out of bounds.")
        if entry == exit_node:
            raise ValueError("Entry and Exit must be distinct cells.")

        self.width: int = width
        self.height: int = height
        self.entry: Tuple[int, int] = entry
        self.exit: Tuple[int, int] = exit_node
        self.seed: Optional[int] = seed

        self.reserved_cells: Set[Tuple[int, int]] = set(
            reserved_cells) if reserved_cells else set()
        self.reserved_cells.discard(entry)
        self.reserved_cells.discard(exit_node)

        self.grid: List[List[int]] = [
            [15 for _ in range(width)] for _ in range(height)]

    def generate(self, perfect: bool = True) -> None:
        if self.seed is not None:
            random.seed(self.seed)

        self.grid = [[15 for _ in range(self.width)]
                     for _ in range(self.height)]
        if perfect:
            self._generate_perfect()
        else:
            self._generate_pacman()

    def _generate_perfect(self) -> None:
        """ Generates a perfect maze using Randomized Kruskal's algorithm."""
        parent: Dict[Tuple[int, int], Tuple[int, int]] = {}

        def find(grid_node: Tuple[int, int]) -> Tuple[int, int]:
            if parent[grid_node] == grid_node:
                return grid_node
            parent[grid_node] = find(parent[grid_node])
            return parent[grid_node]

        def union(node1: Tuple[int, int], node2: Tuple[int, int]) -> None:
            root1 = find(node1)
            root2 = find(node2)
            parent[root1] = root2

        edges: List[Tuple[Tuple[int, int], Tuple[int, int], str]] = []
        for y in range(self.height):
            for x in range(self.width):
                parent[(x, y)] = (x, y)
                if x < self.width - 1:
                    edges.append(((x, y), (x + 1, y), "E"))
                if y < self.height - 1:
                    edges.append(((x, y), (x, y + 1), "S"))

        random.shuffle(edges)

        for n1, n2, direction in edges:
            if n1 in self.reserved_cells or n2 in self.reserved_cells:
                continue

            if find(n1) != find(n2):
                union(n1, n2)
                self._break_wall(n1[0], n1[1], direction)

    def _generate_pacman(self) -> None:
        """Generates a fully connected Pac-Man loop board without dead ends."""
        self._generate_perfect()

        corners = [
            (0, 0), (self.width - 1, 0),
            (0, self.height - 1), (self.width - 1, self.height - 1)
        ]
        center = (self.width // 2, self.height // 2)

        for cx, cy in corners + [center]:
            for d in ["N", "E", "S", "W"]:
                nx, ny = self._get_neighbor(cx, cy, d)
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    if (cx, cy) not in self.reserved_cells and (nx, ny) not in self.reserved_cells:
                        self._break_wall(cx, cy, d)

        extra_breaks = 0
        attempts = 0
        target_breaks = max(2, (self.width * self.height) // 10)

        while extra_breaks < target_breaks and attempts < 100:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            direction = random.choice(["N", "E", "S", "W"])

            nx, ny = self._get_neighbor(x, y, direction)
            if (x, y) in self.reserved_cells or (nx, ny) in self.reserved_cells:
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
        for top in range(y - 2, y + 1):
            for left in range(x - 2, x + 1):
                if not (0 <= top and top + 2 < self.height and 0 <= left and left + 2 < self.width):
                    continue
                if self._is_block_fully_open(left, top):
                    return True
        return False

    def _is_block_fully_open(self, left: int, top: int) -> bool:
        for by in range(top, top + 3):
            for bx in range(left, left + 3):
                if bx < left + 2 and self._has_wall(bx, by, "E"):
                    return False
                if by < top + 2 and self._has_wall(bx, by, "S"):
                    return False
        return True

    def _find_dead_ends(self) -> List[Tuple[int, int]]:
        dead_ends = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.reserved_cells:
                    continue
                open_dirs = sum(
                    1 for d in ["N", "E", "S", "W"] if not self._has_wall(x, y, d))
                if open_dirs == 1:
                    dead_ends.append((x, y))
        return dead_ends

    def _reduce_dead_ends(self, max_passes: int = 3) -> None:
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
                    if (x, y) in self.reserved_cells or (nx, ny) in self.reserved_cells:
                        continue
                    self._break_wall(x, y, d)
                    if self._creates_large_opening(x, y):
                        self._restore_wall(x, y, d)
                        continue
                    break

    def solve(self) -> List[str]:
        """Calculates shortest path from entry to exit via BFS."""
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
                        if (nx, ny) not in visited_nodes and (nx, ny) not in self.reserved_cells:
                            visited_nodes.add((nx, ny))
                            queue.append(((nx, ny), path + [d]))
        return []
