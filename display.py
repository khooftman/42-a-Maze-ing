import os
from src.mazegen.generator import MazeGenerator


def display_ascii(gen: MazeGenerator, show_solution: bool, wall_color: str, pattern_color: str = "YELLOW") -> None:
    """Renders the maze using continuous box-drawing walls and solid colour blocks."""
    colors = {"RESET": "\033[0m", "RED": "\033[31m", "GREEN": "\033[32m", "BLUE": "\033[34m", "YELLOW": "\033[33m"}
    colors_bg = {"RESET": "\033[0m", "RED": "\033[41m", "GREEN": "\033[42m", "BLUE": "\033[44m", "YELLOW": "\033[43m"}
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
        if y == 0:
            return bool(gen.grid[0][x] & 1)
        if y == height:
            return bool(gen.grid[height - 1][x] & 4)
        return bool(gen.grid[y][x] & 1)

    def vert_wall(x: int, y: int) -> bool:
        if x == 0:
            return bool(gen.grid[y][0] & 8)
        if x == width:
            return bool(gen.grid[y][width - 1] & 2)
        return bool(gen.grid[y][x] & 8)

    def is_horiz_path_edge(x: int, y: int) -> bool:
        return 0 < y < height and not horiz_wall(x, y) and frozenset([(x, y - 1), (x, y)]) in path_edges

    def is_vert_path_edge(x: int, y: int) -> bool:
        return not vert_wall(x, y) and frozenset([(x - 1, y), (x, y)]) in path_edges

    junction = {
        (False, False, False, False): " ",
        (True, False, False, False): "\u2575", (False, True, False, False): "\u2576",
        (False, False, True, False): "\u2577", (False, False, False, True): "\u2574",
        (True, True, False, False): "\u2514", (True, False, True, False): "\u2502",
        (True, False, False, True): "\u2518", (False, True, True, False): "\u250c",
        (False, True, False, True): "\u2500", (False, False, True, True): "\u2510",
        (True, True, True, False): "\u251c", (True, True, False, True): "\u2534",
        (True, False, True, True): "\u2524", (False, True, True, True): "\u252c",
        (True, True, True, True): "\u253c",
    }

    def junction_char(ix: int, iy: int) -> str:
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
                line += f"{c}\u2500\u2500\u2500{res}" if horiz_wall(x, y) else "   "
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


def interactive_loop(gen: MazeGenerator, perfect: bool) -> None:
    """Interactive execution driver handling user actions."""
    show_sol = True
    color = "BLUE"
    pattern_color = "YELLOW"

    while True:
        os.system("clear" if os.name == "posix" else "cls")
        display_ascii(gen, show_sol, color, pattern_color)
        print("\n=== A-Maze-ing ===")
        print("1. Regenerate maze")
        print("2. Show/Hide the shortest path")
        print("3. Rotate the wall colours")
        print("4. Change '42' colour")
        print("5. Quit")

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
            color = "RED" if color == "BLUE" else "GREEN" if color == "RED" else "BLUE"
        elif choice == '4':
            pattern_color = "RED" if pattern_color == "YELLOW" else "GREEN" if pattern_color == "RED" else "YELLOW"
