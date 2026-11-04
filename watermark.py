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

    The pattern is built from a fixed list of (dx, dy) offsets tracing a
    "4" shape followed by a "2" shape, with a one-column gap between them.
    Any offset that would land on the entry or exit cell is skipped, so
    the watermark never swallows the maze's start or end point.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.
        entry: (x, y) coordinates of the maze entry, excluded from the pattern.
        exit_node: (x, y) coordinates of the maze exit,
        excluded from the pattern.

    Returns:
        The set of (x, y) coordinates to pass into
        MazeGenerator(reserved_cells=...). Empty if the grid is too small
        to fit the pattern (a warning is printed to the console in that case).
    """
    pattern_width = 7
    pattern_height = 5
    margin = 1

    if (
        width < pattern_width + 2 * margin
        or height < pattern_height + 2 * margin
    ):
        print(
            f"[ERROR] Maze {width}x{height} is too small for the '42' "
            f"pattern (minimum {pattern_width + 2 * margin}x"
            f"{pattern_height + 2 * margin}). Pattern omitted."
        )
        return set()

    start_x = (width - pattern_width) // 2
    start_y = (height - pattern_height) // 2
    center = (width // 2, height // 2)

    offsets_42 = [
        (0, 0), (0, 1), (0, 2),
        (1, 2),
        (2, 2), (2, 3), (2, 4),
        (4, 0), (5, 0), (6, 0),
        (6, 1), (6, 2),
        (5, 2),
        (4, 2), (4, 3), (4, 4),
        (5, 4), (6, 4),
    ]

    reserved_cells: Set[Tuple[int, int]] = set()
    if center in reserved_cells:
        reserved_cells.discard(center)
    for dx, dy in offsets_42:
        fx, fy = start_x + dx, start_y + dy
        if 0 <= fx < width and 0 <= fy < height:
            if (fx, fy) != entry and (fx, fy) != exit_node:
                reserved_cells.add((fx, fy))

    return reserved_cells
