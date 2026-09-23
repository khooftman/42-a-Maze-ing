import sys
import os
from typing import Dict, Any, Tuple, List
import mlx
from src.mazegen.generator import MazeGenerator

# Hoeveel pixels is 1 vakje groot op je scherm?
TILE_SIZE = 24  

def parse_config(filepath: str) -> Dict[str, Any]:
    """Safely extracts configurations, bypassing comments and bad tokens."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Configuration file '{filepath}' not found.")

    config: Dict[str, Any] = {}
    with open(filepath, "r", encoding="utf-8") as file:
        for line_num, line in enumerate(file, 1):
            clean_line = line.strip()
            if not clean_line or clean_line.startswith("#"):
                continue
            if "=" not in clean_line:
                raise ValueError(f"Syntax error on line {line_num}: missing '='.")

            key, value = clean_line.split("=", 1)
            config[key.strip()] = value.strip()

    # Validatie van verplichte velden
    reqs = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
    for req in reqs:
        if req not in config:
            raise KeyError(f"Missing mandatory configuration key: '{req}'")

    try:
        width = int(config["WIDTH"])
        height = int(config["HEIGHT"])
        en_x, en_y = map(int, config["ENTRY"].split(","))
        ex_x, ex_y = map(int, config["EXIT"].split(","))
        perfect = config["PERFECT"].lower() == "true"
        seed = int(config["SEED"]) if "SEED" in config else None
    except ValueError as err:
        raise ValueError(f"Data type cast exception in parameters: {err}") from err

    return {
        "width": width, "height": height,
        "entry": (en_x, en_y), "exit": (ex_x, ex_y),
        "output_file": config["OUTPUT_FILE"],
        "perfect": perfect, "seed": seed
    }

def write_hex_output(gen: MazeGenerator, filepath: str, solution: List[str]) -> None:
    """Saves hex array data alongside trailing routing tracking schema."""
    with open(filepath, "w", encoding="utf-8") as file:
        for y in range(gen.height):
            row_str = "".join(f"{gen.grid[y][x]:X}" for x in range(gen.width))
            file.write(f"{row_str}\n")
        file.write("\n")
        file.write(f"{gen.entry},{gen.entry}\n")
        file.write(f"{gen.exit},{gen.exit}\n")
        file.write(f"{''.join(solution)}\n")

def display_ascii(gen: MazeGenerator, show_solution: bool, wall_color: str) -> None:
    """Renders ANSI-colored terminal baseline graphic system."""
    colors = {"RESET": "\033[0m", "RED": "\033[31m", "GREEN": "\033[32m", "BLUE": "\033[34m", "YELLOW": "\033[33m"}
    c = colors.get(wall_color.upper(), colors["RESET"])
    res = colors["RESET"]

    path_cells = set()
    cx, cy = gen.entry
    path_cells.add((cx, cy))
    solution = gen.solve()
    
    if show_solution:
        for move in solution:
            if move == "N": cy -= 1
            elif move == "E": cx += 1
            elif move == "S": cy += 1
            elif move == "W": cx -= 1
            path_cells.add((cx, cy))

    start_x = int((gen.width - 8) / 2)

    for y in range(gen.height):
        top_line = ""
        for x in range(gen.width):
            has_wall = True if (x, y) in gen.forty_two_cells else bool(gen.grid[y][x] & 1)
            top_line += f"{c}+---" if has_wall else f"{c}+" + "   "
        print(top_line + f"+{res}")

        row_line = ""
        for x in range(gen.width):
            char = " "
            if (x, y) in gen.forty_two_cells:
                char = f"{colors['YELLOW']}4{res}" if (x - start_x) < 4 else f"{colors['YELLOW']}2{res}"
            elif (x, y) == gen.entry:
                char = "S"
            elif (x, y) == gen.exit:
                char = "E"
            elif (x, y) in path_cells:
                char = f"{colors['GREEN']}•{res}"

            has_left_wall = True if (x, y) in gen.forty_two_cells else bool(gen.grid[y][x] & 8)
            wall = f"{c}|" if has_left_wall else " "
            row_line += f"{wall} {char} "
        print(row_line + f"{c}|{res}")

    bot_line = ""
    for x in range(gen.width):
        has_bot_wall = True if (x, gen.height - 1) in gen.forty_two_cells else bool(gen.grid[gen.height - 1][x] & 4)
        bot_line += f"{c}+---" if has_bot_wall else f"{c}+" + "   "
    print(bot_line + f"+{res}")

def draw_graphics(gen: MazeGenerator) -> None:
    """Opent het officiële MiniLibX venster via de pure C-achtige functies."""
    # 1. Initialiseer de MiniLibX pointer (C: mlx_ptr = mlx_init();)
    mlx_ptr = mlx.mlx_init()
    if not mlx_ptr:
        print("[FOUT] mlx_init() heeft een NULL pointer opgeleverd.")
        return

    window_width = gen.width * TILE_SIZE
    window_height = gen.height * TILE_SIZE
    
    # 2. Open het venster met de pure C-volgorde: (mlx_ptr, width, height, title)
    win_ptr = mlx.mlx_new_window(mlx_ptr, window_width, window_height, "A-Maze-ing 42 - Grafische Monitor")
    if not win_ptr:
        print("[FOUT] mlx_new_window() heeft een NULL pointer opgeleverd.")
        return

    # Kleuren definiëren (0xRRGGBB)
    KLEUR_MUUR   = 0x1E1E28   
    KLEUR_PAD    = 0xF0F0F0   
    KLEUR_START  = 0xFF5050   
    KLEUR_EXIT   = 0x50FF50   
    KLEUR_VIER   = 0x00D2FF   # Neon blauw voor de 4
    KLEUR_TWEE   = 0x00FFB4   # Neon groen voor de 2
    KLEUR_ROUTE  = 0xFFEA00   # Felgeel voor de oplossingsroute

    # Bereken de oplossingsroute exact zoals bij de ASCII-weergave
    path_cells = set()
    cx, cy = gen.entry
    path_cells.add((cx, cy))
    solution = gen.solve()
    for move in solution:
        if move == "N": cy -= 1
        elif move == "E": cx += 1
        elif move == "S": cy += 1
        elif move == "W": cx -= 1
        path_cells.add((cx, cy))

    start_x = int((gen.width - 8) / 2)

    # 3. Teken het doolhof tegel voor tegel
    for y in range(gen.height):
        for x in range(gen.width):
            if (x, y) in gen.forty_two_cells:
                kleur = KLEUR_VIER if (x - start_x) < 4 else KLEUR_TWEE
            elif (x, y) == gen.entry:
                kleur = KLEUR_START
            elif (x, y) == gen.exit:
                kleur = KLEUR_EXIT
            elif (x, y) in path_cells:
                kleur = KLEUR_ROUTE  # Geef de routevakjes de gele kleur!
            elif gen.grid[y][x] == 15:
                kleur = KLEUR_MUUR
            else:
                kleur = KLEUR_PAD

            # Teken de tegel van TILE_SIZE x TILE_SIZE pixels via mlx_pixel_put
            for i in range(TILE_SIZE):
                for j in range(TILE_SIZE):
                    pixel_x = (x * TILE_SIZE) + i
                    pixel_y = (y * TILE_SIZE) + j
                    mlx.mlx_pixel_put(mlx_ptr, win_ptr, pixel_x, pixel_y, kleur)
                    
    # 4. Start de loopsystemen (C: mlx_loop(mlx_ptr);)
    mlx.mlx_loop(mlx_ptr)

def interactive_loop(gen: MazeGenerator, perfect: bool) -> None:
    """Interactive execution driver handling user actions."""
    show_sol = True
    color = "BLUE"
    
    while True:
        os.system("clear" if os.name == "posix" else "cls")
        display_ascii(gen, show_sol, color)
        print("\n--- [INTERACTIEVE COMMANDO'S] ---")
        print(" [R] Hergenereer doolhof  | [S] Toon/Verberg Oplossing")
        print(" [C] Wissel Kleur muren   | [Q] Afsluiten")
        
        choice = input("\nKies een actie: ").strip().lower()
        if choice == 'q':
            break
        elif choice == 'r':
            if gen.seed is not None:
                gen.seed += 1
            gen.generate(perfect)
            draw_graphics(gen)
        elif choice == 's':
            show_sol = not show_sol
        elif choice == 'c':
            color = "RED" if color == "BLUE" else "GREEN" if color == "RED" else "BLUE"

def main() -> None:
    """Main application loop."""
    if len(sys.argv) != 2:
        print("[FOUT] Gebruik: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    try:
        cfg = parse_config(sys.argv[1])
        generator = MazeGenerator(cfg["width"], cfg["height"], cfg["entry"], cfg["exit"], cfg["seed"])
        generator.generate(cfg["perfect"])
        
        sol = generator.solve()
        write_hex_output(generator, cfg["output_file"], sol)
        
        # Meteen de GUI opstarten via de pure functies!
        print("[INFO] Grafisch venster start op...")
        draw_graphics(generator)
        
        # Zodra de GUI sluit, start de interactieve terminal loop
        interactive_loop(generator, cfg["perfect"])

    except Exception as error:
        print(f"[CRITICAL FAILURE] Graceful Exit Triggered: {error}")
        sys.exit(1)

if __name__ == "__main__":
    main()
