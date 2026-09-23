"""Project-specific '42' watermark pattern for A-Maze-ing.

This is deliberately kept OUTSIDE the reusable mazegen package: the
MazeGenerator class only knows about a generic set of "reserved_cells"
it must never open a path through. This module is what decides those
reserved cells should spell out "42".
"""
from typing import Set, Tuple


def build_forty_two_pattern(
    width: int,
    height: int,
    entry: Tuple[int, int],
    exit_node: Tuple[int, int],
) -> Set[Tuple[int, int]]:
    """Computes the "42" watermark's cell coordinates, centered in the grid.

    Returns:
        reserved_cells: the set of (x, y) coordinates to pass into
            MazeGenerator(reserved_cells=...).
        digit_map: (x, y) -> "4" or "2", for display purposes only.
    """
    pattern_width = 7
    pattern_height = 5

    if width < pattern_width or height < pattern_height:
        print("[WARNING] Grid too small for '42' pattern. Skipped.")
        return set()

    start_x = (width - pattern_width) // 2
    start_y = (height - pattern_height) // 2

    offsets_42 = [
        ("4", 0, 0), ("4", 0, 1), ("4", 0, 2),
        ("4", 1, 2),
        ("4", 2, 2), ("4", 2, 3), ("4", 2, 4),
        ("2", 4, 0), ("2", 5, 0), ("2", 6, 0),
        ("2", 6, 1), ("2", 6, 2),
        ("2", 5, 2),
        ("2", 4, 2), ("2", 4, 3), ("2", 4, 4),
        ("2", 5, 4), ("2", 6, 4),
    ]

    reserved_cells: Set[Tuple[int, int]] = set()

    for _, dx, dy in offsets_42:
        fx, fy = start_x + dx, start_y + dy
        if 0 <= fx < width and 0 <= fy < height:
            if (fx, fy) != entry and (fx, fy) != exit_node:
                reserved_cells.add((fx, fy))

    return reserved_cells
