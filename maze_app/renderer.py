"""Render an ASCII maze grid with entry, exit, and shortest path markers."""

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


def build_path_cells(
    entry: tuple[int, int],
    path: str,
) -> set[tuple[int, int]]:
    """Convert a NESW path string from entry into a set of (x, y) cells.

    Args:
        entry: Starting coordinates as (x, y).
        path: Sequence of direction characters ('N', 'E', 'S', 'W').

    Returns:
        Set of visited (x, y) coordinates along the path.
    """
    x, y = entry
    cells: set[tuple[int, int]] = set()

    for step in path:
        if step == "N":
            y -= 1
        elif step == "E":
            x += 1
        elif step == "S":
            y += 1
        elif step == "W":
            x -= 1
        cells.add((x, y))

    return cells


def render_grid(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    path: str = "",
    show_path: bool = True,
) -> None:
    """Print an ASCII grid with entry, exit, and optional path markers.

    Args:
        grid: 2D list of cell wall bitmasks (1=N, 2=E, 4=S, 8=W).
        entry: Entry coordinates as (x, y).
        exit_pos: Exit coordinates as (x, y).
        path: Shortest path string from entry to exit.
        show_path: Whether to display path markers ('*').
    """
    if not grid or not grid[0]:
        return

    path_cells = build_path_cells(entry, path) if show_path else set()

    for y, row in enumerate(grid):
        top = ""
        mid = ""
        for x, cell in enumerate(row):
            top += "+" + ("---" if cell & NORTH else "   ")
            left = "|" if cell & WEST else " "

            if (x, y) == entry:
                center = " E "
            elif (x, y) == exit_pos:
                center = " S "
            elif (x, y) in path_cells:
                center = " * "
            else:
                center = "   "

            mid += f"{left}{center}"

        top += "+"
        mid += "|" if row[-1] & EAST else " "
        print(top)
        print(mid)

    bottom = ""
    for cell in grid[-1]:
        bottom += "+" + ("---" if cell & SOUTH else "   ")
    bottom += "+"
    print(bottom)


if __name__ == "__main__":
    sample_grid = [
        [9, 5, 3],
        [12, 10, 15],
    ]
    sample_entry = (0, 0)
    sample_exit = (2, 1)
    sample_path = "EES"

    print(build_path_cells(sample_entry, sample_path))
    render_grid(
        sample_grid,
        entry=sample_entry,
        exit_pos=sample_exit,
        path=sample_path,
    )