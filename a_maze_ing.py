"""Entry point for the A-Maze-ing maze generator and CLI viewer."""

import sys

from maze_app.config_parser import ConfigError, parse_config
from maze_app.menu import run_menu
from maze_app.output_writer import write_maze

try:
    from mazegen.generator import MazeGenerator
except ImportError:
    class MazeGenerator:  # type: ignore[no-redef]
        """Temporary fallback until mazegen.generator defines MazeGenerator."""

        def __init__(
            self,
            width: int,
            height: int,
            entry: tuple[int, int],
            exit_pos: tuple[int, int],
            perfect: bool,
            seed: int | None = None,
        ) -> None:
            """Store fallback configuration and initialize generated state."""
            self.width = width
            self.height = height
            self.entry = entry
            self.exit = exit_pos
            self.perfect = perfect
            self.seed = seed
            self.grid: list[list[int]] = []
            self.path: str = ""
            self.pattern_cells: set[tuple[int, int]] = set()

        def generate(self) -> None:
            """Populate a placeholder closed grid and sample NESW path."""
            self.grid = [
                [15 for _ in range(self.width)]
                for _ in range(self.height)
            ]
            steps = max(0, min(self.exit[0], self.width - 1) - self.entry[0])
            self.path = "E" * steps
            self.pattern_cells = set()


def main() -> int:
    """Parse config, generate the initial maze, write output, and run menu."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 1

    config_path = sys.argv[1]

    try:
        config = parse_config(config_path)
        gen = MazeGenerator(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit_pos=config.exit,
            perfect=config.perfect,
            seed=config.seed,
        )
        gen.generate()

        if not gen.pattern_cells:
            print(
                "Warning: maze is too small to fit the '42' pattern.",
                file=sys.stderr,
            )

        write_maze(gen, config.output_file)
        run_menu(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit_pos=config.exit,
            perfect=config.perfect,
            seed=config.seed,
        )
    except (ConfigError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print()
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
