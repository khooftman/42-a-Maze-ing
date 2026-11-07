"""Each raise ends the function at the first problem. The fix is the same as before: append to a list and raise once at the end. Use a plain ValueError with the messages joined by newlines. A custom exception class isn’t needed.
a_maze_ing.py: replace parse_config
"""



REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]


def parse_int(
        key: str, config: Dict[str, str], errors: List[str],
) -> Optional[int]:
    """Parses config[key] as an int; records an error and returns None."""
    if key not in config:
        return None
    try:
        return int(config[key])
    except ValueError:
        errors.append(f"{key} must be an integer, got '{config[key]}'.")
        return None


def parse_pair(
        key: str, config: Dict[str, str], errors: List[str],
) -> Optional[Tuple[int, int]]:
    """Parses config[key] as 'x,y'; records an error and returns None."""
    if key not in config:
        return None
    parts = [p.strip() for p in config[key].split(",")]
    try:
        if len(parts) != 2:
            raise ValueError
        return int(parts[0]), int(parts[1])
    except ValueError:
        errors.append(f"{key} must be two integers 'x,y', "
                      f"got '{config[key]}'.")
        return None


def parse_config(filepathAdd Optional, Tuple to your typing import.

Two bugs in the old version are fixed along the way:

PERFECT was value.lower() == "true", so PERFECT=banana silently became False. The scale explicitly tests an incorrect boolean, so it must be an error.
Keys were not uppercased, so width=20 counted as a missing key. The scale says lower case is OK.

generator.py: replace the validation at the top of __init__: str) -> Dict[str, Any]:
    """Reads the config file, collecting every error before raising."""
    errors: List[str] = []
    config: Dict[str, str] = {}
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            for line_num, line in enumerate(file, 1):
                clean = line.strip()
                if not clean or clean.startswith("#"):
                    continue
                if "=" not in clean:
                    errors.append(
                        f"Line {line_num}: expected KEY=VALUE, "
                        f"got '{clean}'.")
                    continue
                key, value = clean.split("=", 1)
                config[key.strip().upper()] = value.strip()
    except FileNotFoundError:
        raise ValueError(f"Configuration file '{filepath}' not found.")

    for req in REQUIRED_KEYS:
        if req not in config:
            errors.append(f"Missing mandatory key: '{req}'.")

    width = parse_int("WIDTH", config, errors)
    height = parse_int("HEIGHT", config, errors)
    seed = parse_int("SEED", config, errors)
    entry = parse_pair("ENTRY", config, errors)
    exit_node = parse_pair("EXIT", config, errors)

    perfect: Optional[bool] = None
    if "PERFECT" in config:
        raw = config["PERFECT"].lower()
        if raw in ("true", "false"):
            perfect = raw == "true"
        else:
            errors.append(
                f"PERFECT must be True or False, got '{config['PERFECT']}'.")

    if errors:
        raise ValueError("\n".join(errors))

    return {
        "width": width, "height": height,
        "entry": entry, "exit": exit_node,
        "output_file": config["OUTPUT_FILE"],
        "perfect": perfect, "seed": seed,
    }


"""Add Optional, Tuple to your typing import.

Two bugs in the old version are fixed along the way:

PERFECT was value.lower() == "true", so PERFECT=banana silently became False. The scale explicitly tests an incorrect boolean, so it must be an error.
Keys were not uppercased, so width=20 counted as a missing key. The scale says lower case is OK.

generator.py: replace the validation at the top of __init__"""

        errors: List[str] = []
        reserved = reserved_cells or set()

        size_ok = width >= 3 and height >= 3
        if not size_ok:
            errors.append("Maze dimensions must be at least 3x3.")

        entry_ok = size_ok and (
            0 <= entry[0] < width and 0 <= entry[1] < height)
        exit_ok = size_ok and (
            0 <= exit_node[0] < width and 0 <= exit_node[1] < height)
        if size_ok and not entry_ok:
            errors.append(f"ENTRY {entry} is out of bounds.")
        if size_ok and not exit_ok:
            errors.append(f"EXIT {exit_node} is out of bounds.")

        if entry_ok and exit_ok and entry == exit_node:
            errors.append("ENTRY and EXIT must be distinct cells.")
        if entry_ok and entry in reserved:
            errors.append(f"ENTRY {entry} lies inside the '42' pattern.")
        if exit_ok and exit_node in reserved:
            errors.append(f"EXIT {exit_node} lies inside the '42' pattern.")

        if errors:
            raise ValueError("\n".join(errors))

"""Each check only runs when the values it depends on are valid. For example, you don’t test whether an out-of-bounds entry is in the 42, and you don’t test bounds when the size is already invalid. That avoids noisy follow-up errors.

main: print each message on its own line"""


    except ValueError as error:
        for message in str(error).splitlines():
            print(f"[ERROR] {message}")
        sys.exit(1)
    except Exception as error:
        print(f"[CRITICAL FAILURE] Graceful Exit Triggered: {error}")
        sys.exit(1)

"""Put the ValueError handler before the generic one.

One limitation to know about: format errors (letters in WIDTH) and semantic errors (entry in the 42) are reported in two stages. If WIDTH can’t be parsed, the program can’t know whether ENTRY fits in the maze. So it reports the format errors first, and after you fix them, the semantic ones. This is the “skip dependent checks” rule, and it’s fine for the evaluation."""