import sys
import os
from typing import Dict, Any, List
from src.mazegen.generator import MazeGenerator
from display import interactive_loop
from watermark import build_forty_two_pattern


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
                raise ValueError(
                    f"Syntax error on line {line_num}: missing '='.")

            key, value = clean_line.split("=", 1)
            config[key.strip()] = value.strip()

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
        raise ValueError(
            f"Data type cast exception in parameters: {err}") from err

    return {
        "width": width, "height": height,
        "entry": (en_x, en_y), "exit": (ex_x, ex_y),
        "output_file": config["OUTPUT_FILE"],
        "perfect": perfect, "seed": seed
    }


def write_hex_output(gen: MazeGenerator, filepath: str, solution: List[str]) -> None:
    """Writes the maze grid in hex format, followed by entry, exit, and solution path.."""
    with open(filepath, "w", encoding="utf-8") as file:
        for y in range(gen.height):
            row_str = "".join(f"{gen.grid[y][x]:X}" for x in range(gen.width))
            file.write(f"{row_str}\n")
        file.write("\n")
        file.write(f"{gen.entry[0]},{gen.entry[1]}\n")
        file.write(f"{gen.exit[0]},{gen.exit[1]}\n")
        file.write(f"{''.join(solution)}\n")


def main() -> None:
    """Main application loop."""
    if len(sys.argv) != 2:
        print("[ERROR] Write: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    try:
        cfg = parse_config(sys.argv[1])
        reserved = build_forty_two_pattern(cfg["width"], cfg["height"], cfg["entry"], cfg["exit"])
        generator = MazeGenerator(
            cfg["width"], cfg["height"], cfg["entry"], cfg["exit"], cfg["seed"], reserved_cells=reserved)
        generator.generate(cfg["perfect"])

        sol = generator.solve()
        write_hex_output(generator, cfg["output_file"], sol)

        interactive_loop(generator, cfg["perfect"])

    except Exception as error:
        print(f"[CRITICAL FAILURE] Graceful Exit Triggered: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
