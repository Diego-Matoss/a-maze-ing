"""Parser for the A-maze-ing configuration file."""

from dataclasses import dataclass


MANDATORY_KEYS: frozenset[str] = frozenset({
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT"
})

OPTIONAL_KEYS: frozenset[str] = frozenset({
    "SEED"
})


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


@dataclass(frozen=True)
class Config:
    """Validated maze configuration.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        output_file: Path of the output file.
        perfect: Whether the maze must be perfect.
        seed: Random seed, or None for a random one.
    """
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None


def read_config_lines(path: str) -> list[str]:
    """Read a configuration file and return its raw lines.

    Args:
        path: Path to the configuration file.

    Returns:
        The lines of the file, in order.

    Raises:
        ConfigError: If the file cannot be read.
    """
    lines: list[str] = []

    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    except (OSError, ValueError) as e:
        raise ConfigError(f"Cannot read '{path}': {e}") from e

    return lines


def clean_config_lines(lines: list[str]) -> list[str]:
    """Remove comments and blank lines from raw config lines.

    Args:
        lines: Raw lines as returned by read_config_lines.

    Returns:
        The meaningful lines, without surrounding whitespace
        or trailing newlines.
    """
    clean_lines: list[str] = []
    for line in lines:
        line = line.strip()
        if line.startswith("#") or not line:
            continue
        clean_lines.append(line)

    return clean_lines


def parse_key_values(lines: list[str]) -> dict[str, str]:
    """Split clean config lines into a key/value mapping.

    Each line must have the form KEY=VALUE. Only the first '=' separates
    the key from the value, so the value may itself contain '='.
    Surrounding whitespace is removed from both key and value, and keys
    are converted to uppercase, so 'width = 20' is read as WIDTH=20.

    Args:
        lines: Lines as returned by clean_config_lines.

    Returns:
        A dict mapping each uppercase key to its raw string value.

    Raises:
        ConfigError: If a line has no '=', the key or the value is
            empty, or a key appears more than once (case-insensitive).
    """
    clean_dict: dict[str, str] = {}
    for line in lines:
        key, sep, value = line.partition("=")
        key = key.strip()
        key = key.upper()
        value = value.strip()
        if not sep:
            raise ConfigError(f"Invalid line '{line}': Separator not found")
        if not key:
            raise ConfigError(f"Invalid line '{line}': Key not found")
        if not value:
            raise ConfigError(f"Invalid line '{line}': Value not found")
        if key in clean_dict:
            raise ConfigError(f"Invalid line '{line}': Duplicate key '{key}'")

        clean_dict[key] = value

    return clean_dict


def check_keys(raw: dict[str, str]) -> None:
    """Check that all required keys are present and none is unknown.

    Args:
        raw: Mapping as returned by parse_key_values.

    Raises:
        ConfigError: If a required key is missing or an unknown key
            is present.
    """
    raw_set = set(raw)
    missing_keys = sorted(MANDATORY_KEYS - raw_set)
    unknown_keys = sorted(raw_set - (MANDATORY_KEYS | OPTIONAL_KEYS))

    if unknown_keys:
        raise ConfigError(f"Unknown keys: {', '.join(unknown_keys)}")
    if missing_keys:
        raise ConfigError(f"Missing keys: {', '.join(missing_keys)}")


def parse_int(key: str, value: str) -> int:
    """Convert a config value to an integer.

    Args:
        key: Name of the config key, used in error messages.
        value: Raw string value.

    Returns:
        The value as an integer.

    Raises:
        ConfigError: If the value is not a valid integer.
    """
    try:
        number = int(value)
    except ValueError as e:
        raise ConfigError(f"{key} must be an integer, got '{value}'") from e

    return number


def parse_coordinates(key: str, value: str) -> tuple[int, int]:
    """Convert an 'x,y' config value to a coordinate tuple.

    Args:
        key: Name of the config key, used in error messages.
        value: Raw string value, such as '0,0'.

    Returns:
        The coordinates as (x, y).

    Raises:
        ConfigError: If the value is not two integers separated
            by a comma.
    """
    parts = value.split(",")

    if len(parts) != 2:
        raise ConfigError(f"{key} must be two integers separated by a comma, "
                          f"got '{value}'")

    x_text, y_text = parts

    x = parse_int(key, x_text)
    y = parse_int(key, y_text)

    return (x, y)


def parse_bool(key: str, value: str) -> bool:
    """Convert a 'True'/'False' config value to a boolean, ignoring case.

    Args:
        key: Name of the config key, used in error messages.
        value: Raw string value.

    Returns:
        The value as a boolean.

    Raises:
        ConfigError: If the value is not True or False.
    """
    if value.upper() == "TRUE":
        return True
    elif value.upper() == "FALSE":
        return False

    raise ConfigError(f"{key} must be True or False, got '{value}'")


def build_config(raw: dict[str, str]) -> Config:
    """Convert raw config values into a typed Config.

    Args:
        raw: Mapping already checked by check_keys.

    Returns:
        A Config with every value converted to its type.

    Raises:
        ConfigError: If a value cannot be converted.
    """
    seed_text = raw.get("SEED")
    seed: int | None = None
    if seed_text is not None:
        seed = parse_int("SEED", seed_text)

    return Config(
        width=parse_int("WIDTH", raw["WIDTH"]),
        height=parse_int("HEIGHT", raw["HEIGHT"]),
        entry=parse_coordinates("ENTRY", raw["ENTRY"]),
        exit=parse_coordinates("EXIT", raw["EXIT"]),
        output_file=raw["OUTPUT_FILE"],
        perfect=parse_bool("PERFECT", raw["PERFECT"]),
        seed=seed
    )


def check_in_bounds(
    name: str, cell: tuple[int, int], width: int, height: int
) -> None:
    """Check that a cell lies inside the maze.

    Args:
        name: Config key of the cell, used in error messages.
        cell: Cell as (x, y).
        width: Maze width.
        height: Maze height.

    Raises:
        ConfigError: If the cell is outside the maze.
    """
    x, y = cell
    if not 0 <= x < width or not 0 <= y < height:
        raise ConfigError(f"{name} {cell} is outside the maze: "
                          f"x must be 0-{width - 1}, y must be 0-{height - 1}")


def validate_config(config: Config) -> None:
    """Check that the converted config values make sense for a maze.

    Args:
        config: Config as returned by build_config.

    Raises:
        ConfigError: If the size is not positive, the entry or exit
            is outside the maze, or entry and exit are the same cell.
    """
    if config.width <= 0:
        raise ConfigError(f"WIDTH must be positive, got {config.width}")
    if config.height <= 0:
        raise ConfigError(f"HEIGHT must be positive, got {config.height}")

    check_in_bounds("ENTRY", config.entry, config.width, config.height)
    check_in_bounds("EXIT", config.exit, config.width, config.height)

    if config.exit == config.entry:
        raise ConfigError("ENTRY and EXIT must be different, "
                          f"both are {config.entry}")


def parse_config(path: str) -> Config:
    """Read, parse and validate a maze configuration file.

    This is the entry point of the module: it runs every parsing
    step in order and returns a ready-to-use Config.

    Args:
        path: Path to the configuration file.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file cannot be read or any value
            is missing or invalid.
    """
    lines = read_config_lines(path)
    clean_lines = clean_config_lines(lines)
    raw = parse_key_values(clean_lines)
    check_keys(raw)
    config = build_config(raw)
    validate_config(config)

    return config
