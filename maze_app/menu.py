"""Interactive CLI menu for displaying and controlling the A-Maze-ing grid."""

from maze_app.renderer import render_grid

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
            """Store fallback maze configuration and initialize state."""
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
            """Generate a placeholder closed grid and sample path string."""
            # 15 = N(1) + E(2) + S(4) + W(8) closed walls
            self.grid = [
                [15 for _ in range(self.width)]
                for _ in range(self.height)
            ]
            steps = max(0, min(self.exit[0], self.width - 1) - self.entry[0])
            self.path = "E" * steps
            self.pattern_cells = set()


def get_user_choice() -> str:
    """Read and sanitize the user's menu selection."""
    return input("Choice? (1-4): ").strip()


def print_menu() -> None:
    """Print the interactive CLI menu options."""
    print("=== A-Maze-ing ===")
    print("1. Re-generate a new maze")
    print("2. Show / Hide the shortest path")
    print("3. Rotate the wall colours")
    print("4. Quit")


def run_menu(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    perfect: bool,
    seed: int | None = None,
) -> None:
    """Run the interactive maze display and control loop.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates as (x, y).
        exit_pos: Exit coordinates as (x, y).
        perfect: Whether the generated maze should be perfect.
        seed: Optional initial random seed.
    """
    current_seed = seed
    show_path = True
    color_index = 0

    gen = MazeGenerator(
        width,
        height,
        entry,
        exit_pos,
        perfect,
        current_seed,
    )
    gen.generate()

    while True:
        render_grid(
            gen.grid,
            entry=gen.entry,
            exit_pos=gen.exit,
            path=gen.path,
            show_path=show_path,
            pattern_cells=gen.pattern_cells,
            color_index=color_index,
        )
        print_menu()

        choice = get_user_choice()
        if choice == "1":
            current_seed = None if current_seed is None else current_seed + 1
            gen = MazeGenerator(
                width,
                height,
                entry,
                exit_pos,
                perfect,
                current_seed,
            )
            gen.generate()
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index += 1
        elif choice == "4":
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 4.")


if __name__ == "__main__":
    run_menu(
        width=11,
        height=9,
        entry=(0, 1),
        exit_pos=(9, 7),
        perfect=True,
        seed=42,
    )
