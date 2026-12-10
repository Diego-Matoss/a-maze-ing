"""Parser for the A-maze-ing configuration file"""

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
