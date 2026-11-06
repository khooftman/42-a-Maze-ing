"""Entry point for A-Maze-ing.
Parses a config file, builds a maze (embedding the '42' watermark),
writes the hex-encoded maze file, then hands off to the interactive
terminal display.
"""
import sys
from typing import Dict, Any, List
from src.mazegen.generator import MazeGenerator
from display import interactive_loop
from watermark import build_forty_two_pattern


def parse_config(filepath: str) -> Dict[str, Any]:
    """Reads and validates a maze configuration file.

    Expects one KEY=VALUE pair per line. Blank lines and lines starting
    with '#' are ignored. Requires WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE,
    and PERFECT; SEED is optional.

    Args:
        filepath: Path to the configuration file.

    Returns:
        A dict with keys: "width" (int), "height" (int), "entry"
        (Tuple[int, int]), "exit" (Tuple[int, int]), "output_file" (str),
        "perfect" (bool), and "seed" (Optional[int]).

    Raises:
        FileNotFoundError: If filepath does not exist.
        ValueError: If a line is missing '=', or a value can't be parsed
            into its expected type (e.g. WIDTH isn't an integer).
        KeyError: If a mandatory key is missing from the file.
    """
    config: Dict[str, Any] = {}
    try:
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
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file '{filepath}' not found.")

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


def write_hex_output(
        gen: MazeGenerator,
        filepath: str,
        solution: List[str],
) -> None:
    """Writes the maze to a file in the subject's hex-encoded format.

    Each row of the grid is written as one line of hex digits (one digit
    per cell, encoding which of its 4 walls are closed). After a blank
    line: the entry coordinates, the exit coordinates, and the solution
    path as a string of N/E/S/W moves, each on its own line.

    Args:
        gen: The generated (and solved) maze to write out.
        filepath: Destination file path.
        solution: The move sequence from entry to exit, as returned by
            gen.solve().
    """
    with open(filepath, "w", encoding="utf-8") as file:
        for y in range(gen.height):
            row_str = "".join(f"{gen.grid[y][x]:X}" for x in range(gen.width))
            file.write(f"{row_str}\n")
        file.write("\n")
        file.write(f"{gen.entry[0]},{gen.entry[1]}\n")
        ex_x, ex_y = gen.exit
        file.write(f"{ex_x},{ex_y}\n")
        file.write(f"{''.join(solution)}\n")


def main() -> None:
    """Parses config, generates the maze, writes output, and starts the UI.

    Expects exactly one command-line argument: the path to a config file.
    Any error during parsing, generation, or output writing is caught and
    reported with a clear message rather than crashing with a traceback.
    """
    if len(sys.argv) != 2:
        print("[ERROR] Write: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    try:
        cfg = parse_config(sys.argv[1])
        reserved = build_forty_two_pattern(
            cfg["width"],
            cfg["height"],
            cfg["entry"],
            cfg["exit"],
        )
        notice = ""
        if not reserved:
            notice = (
                f"[ERROR] Maze {cfg['width']}x{cfg['height']} is too small "
                "for the '42' pattern: pattern omitted."
            )
        generator = MazeGenerator(
            cfg["width"],
            cfg["height"],
            cfg["entry"],
            cfg["exit"],
            cfg["seed"],
            reserved_cells=reserved,
        )
        generator.generate(cfg["perfect"])

        sol = generator.solve()
        write_hex_output(generator, cfg["output_file"], sol)

        interactive_loop(generator, cfg["perfect"], notice)

    except Exception as error:
        print(f"[CRITICAL FAILURE] Graceful Exit Triggered: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
