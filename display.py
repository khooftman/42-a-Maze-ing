"""Terminal display and interactive control loop for A-Maze-ing.

Kept separate from a_maze_ing.py (the entry point) and from the mazegen
package (the reusable generation engine): this module is purely
presentation-layer, specific to this project's terminal/ANSI rendering.
"""
from src.mazegen.generator import MazeGenerator


def display_ascii(
        gen: MazeGenerator,
        show_solution: bool,
        wall_color: str,
        pattern_color: str = "YELLOW",
) -> None:
    """Renders one frame of the maze to the terminal.

    Draws continuous box-drawing walls by resolving, at each grid intersection,
    which of the four possible wall "arms" are present and picking the
    matching Unicode junction character.
    Entry, exit, the solution path, and the reserved-cell pattern are all
    rendered as solid colour blocks.

    Args:
        gen: The maze to render. Uses gen.grid, gen.entry, gen.exit,
            gen.reserved_cells, and gen.solve().
        show_solution: If True, highlights the shortest entry-to-exit path.
        wall_color: One of "RED", "GREEN", "BLUE", "YELLOW".
            Falls back to no colour if unrecognised.
        pattern_color: Colour for the reserved-cell pattern, same accepted
            values as wall_color. Defaults to "YELLOW".
    """
    colors = {
        "RESET": "\033[0m",
        "RED": "\033[31m",
        "GREEN": "\033[32m",
        "BLUE": "\033[34m",
        "YELLOW": "\033[33m",
    }
    colors_bg = {
        "RESET": "\033[0m",
        "RED": "\033[41m",
        "GREEN": "\033[42m",
        "BLUE": "\033[44m",
        "YELLOW": "\033[43m",
    }
    c = colors.get(wall_color.upper(), colors["RESET"])
    res = colors["RESET"]
    pc_bg = colors_bg.get(pattern_color.upper(), colors_bg["YELLOW"])
    path_bg = colors_bg["GREEN"]

    solution = gen.solve()
    path_edges = set()
    cx, cy = gen.entry
    path_cells = {(cx, cy)}
    if show_solution:
        for move in solution:
            prev = (cx, cy)
            if move == "N":
                cy -= 1
            elif move == "E":
                cx += 1
            elif move == "S":
                cy += 1
            elif move == "W":
                cx -= 1
            path_cells.add((cx, cy))
            path_edges.add(frozenset([prev, (cx, cy)]))

    width, height = gen.width, gen.height

    def horiz_wall(x: int, y: int) -> bool:
        """Checks whether a horizontal wall segment exists
        at column x, row-boundary y.
        """
        if y == 0:
            return bool(gen.grid[0][x] & 1)
        if y == height:
            return bool(gen.grid[height - 1][x] & 4)
        return bool(gen.grid[y][x] & 1)

    def vert_wall(x: int, y: int) -> bool:
        """Checks whether a vertical wall segment exists
        at column-boundary x, row y.
        """
        if x == 0:
            return bool(gen.grid[y][0] & 8)
        if x == width:
            return bool(gen.grid[y][width - 1] & 2)
        return bool(gen.grid[y][x] & 8)

    def is_horiz_path_edge(x: int, y: int) -> bool:
        """Checks whether the solution path crosses
        this horizontal wall gap.
        """
        return (
            0 < y < height
            and not horiz_wall(x, y)
            and frozenset([(x, y - 1), (x, y)]) in path_edges
        )

    def is_vert_path_edge(x: int, y: int) -> bool:
        """Checks whether the solution path crosses this vertical wall gap."""
        return (
            not vert_wall(x, y)
            and frozenset([(x - 1, y), (x, y)])
            in path_edges
        )

    junction = {
        (False, False, False, False): " ",
        (True, False, False, False): "\u2575",
        (False, True, False, False): "\u2576",
        (False, False, True, False): "\u2577",
        (False, False, False, True): "\u2574",
        (True, True, False, False): "\u2514",
        (True, False, True, False): "\u2502",
        (True, False, False, True): "\u2518",
        (False, True, True, False): "\u250c",
        (False, True, False, True): "\u2500",
        (False, False, True, True): "\u2510",
        (True, True, True, False): "\u251c",
        (True, True, False, True): "\u2534",
        (True, False, True, True): "\u2524",
        (False, True, True, True): "\u252c",
        (True, True, True, True): "\u253c",
    }

    def junction_char(ix: int, iy: int) -> str:
        """Picks the correct box-drawing character for the grid
        point (ix, iy).
        """
        n = iy > 0 and vert_wall(ix, iy - 1)
        s = iy < height and vert_wall(ix, iy)
        w = ix > 0 and horiz_wall(ix - 1, iy)
        e = ix < width and horiz_wall(ix, iy)
        return junction[(n, e, s, w)]

    for y in range(height + 1):
        line = ""
        for x in range(width):
            line += f"{c}{junction_char(x, y)}{res}"
            if is_horiz_path_edge(x, y):
                line += f"{path_bg}   {res}"
            else:
                line += (
                    f"{c}\u2500\u2500\u2500{res}" if horiz_wall(x, y)
                    else "   "
                )
        line += f"{c}{junction_char(width, y)}{res}"
        print(line)

        if y < height:
            row = ""
            for x in range(width):
                if is_vert_path_edge(x, y):
                    row += f"{path_bg} {res}"
                else:
                    row += f"{c}\u2502{res}" if vert_wall(x, y) else " "
                char = " "
                bg = ""
                if (x, y) == gen.entry:
                    bg = colors_bg["BLUE"]
                elif (x, y) == gen.exit:
                    bg = colors_bg["RED"]
                elif (x, y) in gen.reserved_cells:
                    bg = pc_bg
                elif (x, y) in path_cells:
                    bg = path_bg
                content = f"{bg} {char} {res}" if bg else f" {char} "
                row += content
            if is_vert_path_edge(width, y):
                row += f"{path_bg} {res}"
            else:
                row += f"{c}\u2502{res}" if vert_wall(width, y) else " "
            print(row)


def interactive_loop(
        gen: MazeGenerator,
        perfect: bool,
        notice: str = "",
) -> None:
    """Runs the turn-based interactive display loop until the user quits.

    Each iteration clears the screen, renders the current maze, prints the
    menu, and waits for a keypress. Options let the user regenerate the
    maze, toggle the solution path, and cycle the wall/pattern colours.

    Args:
        gen: The maze to display and interact with.
        perfect: Whether regeneration should build a perfect maze (True)
            or a Pac-Man-style board (False). Passed straight through to
            gen.generate() on each regeneration.
    """
    show_sol = True
    color = "BLUE"
    pattern_color = "YELLOW"

    while True:
        print("\033[2J\033[3J\033[H", end="")
        display_ascii(gen, show_sol, color, pattern_color)
        print("\n=== A-Maze-ing ===")
        print("1. Regenerate maze")
        print("2. Show/Hide the shortest path")
        print("3. Rotate the wall colours")
        if gen.reserved_cells:
            print("4. Change '42' colour")
        else:
            print("4. Change '42' colour (unavailable: no 42 pattern)")
        print("5. Quit")
        if notice:
            print(f"\n{notice}")

        choice = input("\nChoice? (1-5): ").strip()
        if choice == '5':
            break
        if choice == '1':
            if gen.seed is not None:
                gen.seed += 1
            gen.generate(perfect)
        elif choice == '2':
            show_sol = not show_sol
        elif choice == '3':
            if color == "BLUE":
                color = "RED"
            elif color == "RED":
                color = "GREEN"
            else:
                color = "BLUE"
        elif choice == '4':
            if pattern_color == "YELLOW":
                pattern_color = "RED"
            elif pattern_color == "RED":
                pattern_color = "GREEN"
            else:
                pattern_color = "YELLOW"
