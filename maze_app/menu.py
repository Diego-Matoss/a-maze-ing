# El menú debe de contar con al menos estas 4 opciones:
# 1. Re-generate a new maze
# 2. Show / Hide the shortnest path
# 3. Rotate the wall colours
# 4. Quit
# cebezera = "=== A-Maze-ing ==="
# Bottom = "Choice? (1-4): _"

# para el 2. probar color un reset anssi a set de tuplas del path
# ya dibujado para no regenerar uno nuevo.

from maze_app.renderer import render_grid
#from mazegen.generator import MazeGenerator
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
            self.width = width
            self.height = height
            self.entry = entry
            self.exit = exit_pos
            self.perfect = perfect
            self.seed = seed
            self.grid: list[list[int]] = []
            self.path: list[tuple[int, int]] = []
            self.pattern_cells: set[tuple[int, int]] = set()

        def generate(self) -> None:
            # 15 = N(1) + E(2) + S(4) + W(8) closed walls
            self.grid = [[15 for _ in range(self.width)] for _ in range(self.height)]
            self.path = [
                (x, self.entry[1])
                for x in range(self.entry[0], min(self.exit[0] + 1, self.width))
            ]
            self.pattern_cells = set()


def get_user_choice() -> str:
    return input("Choice? (1-4): ").strip()


def print_menu() -> None:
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
    current_seed = seed
    show_path = True
    color_index = 0

    gen = MazeGenerator(width, height, entry, exit_pos, perfect, current_seed)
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

