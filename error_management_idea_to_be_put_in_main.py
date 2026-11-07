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


def parse_config(filepath: str) -> Dict[str, Any]:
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