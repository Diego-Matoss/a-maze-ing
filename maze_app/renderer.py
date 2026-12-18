"""Render an ASCII maze grid with box-drawing walls, colors, and markers."""

NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8

RESET = "\033[0m"
WALL_COLORS = [
    "\033[37m",  # Light gray
    "\033[36m",  # Cyan
    "\033[33m",  # Yellow
    "\033[32m",  # Green
    "\033[34m",  # Blue
]

# Bitmask of connected wall segments around a grid vertex:
# 1 = Up, 2 = Right, 4 = Down, 8 = Left
BOX_CHARS: dict[int, str] = {
    0: " ",
    1: "╵",
    2: "╶",
    3: "└",
    4: "╷",
    5: "│",
    6: "┌",
    7: "├",
    8: "╴",
    9: "┘",
    10: "─",
    11: "┴",
    12: "┐",
    13: "┤",
    14: "┬",
    15: "┼",
}


def colorize(text: str, color: str) -> str:
    """Wrap text with an ANSI color sequence and reset at the end.

    Args:
        text: Text fragment to colorize.
        color: ANSI escape sequence prefix.

    Returns:
        Colorized text string ending with ANSI reset.
    """
    return f"{color}{text}{RESET}"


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


def _vertex_char(grid: list[list[int]], vx: int, vy: int) -> str:
    """Return the box-drawing junction character at grid vertex (vx, vy).

    Args:
        grid: 2D list of cell wall bitmasks.
        vx: Vertex column index in range [0, width].
        vy: Vertex row index in range [0, height].

    Returns:
        Single Unicode box-drawing character matching connected walls.
    """
    height = len(grid)
    width = len(grid[0])
    mask = 0

    # Up segment: vertical wall between (vx - 1, vy - 1) and (vx, vy - 1)
    if vy > 0:
        if (vx > 0 and grid[vy - 1][vx - 1] & EAST) or (
            vx < width and grid[vy - 1][vx] & WEST
        ):
            mask |= 1

    # Right segment: horizontal wall above (vx, vy) or below (vx, vy - 1)
    if vx < width:
        if (vy > 0 and grid[vy - 1][vx] & SOUTH) or (
            vy < height and grid[vy][vx] & NORTH
        ):
            mask |= 2

    # Down segment: vertical wall between (vx - 1, vy) and (vx, vy)
    if vy < height:
        if (vx > 0 and grid[vy][vx - 1] & EAST) or (
            vx < width and grid[vy][vx] & WEST
        ):
            mask |= 4

    # Left segment: horizontal wall above (vx - 1, vy)
    # or below (vx - 1, vy - 1)
    if vx > 0:
        if (vy > 0 and grid[vy - 1][vx - 1] & SOUTH) or (
            vy < height and grid[vy][vx - 1] & NORTH
        ):
            mask |= 8

    return BOX_CHARS[mask]


def render_grid(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    path: str = "",
    show_path: bool = True,
    pattern_cells: set[tuple[int, int]] | None = None,
    color_index: int = 0,
) -> None:
    """Print an ASCII/Unicode box-drawing maze with colors and markers.

    Args:
        grid: 2D list of cell wall bitmasks (1=N, 2=E, 4=S, 8=W).
        entry: Entry coordinates as (x, y).
        exit_pos: Exit coordinates as (x, y).
        path: Shortest path string from entry to exit.
        show_path: Whether to display path markers ('*').
        pattern_cells: Optional set of (x, y) coordinates for the '42' pattern.
        color_index: Index used to select a wall color from WALL_COLORS.
    """
    if not grid or not grid[0]:
        return

    wall_color = WALL_COLORS[color_index % len(WALL_COLORS)]
    path_cells = build_path_cells(entry, path) if show_path else set()
    active_pattern = pattern_cells if pattern_cells is not None else set()
    height = len(grid)
    width = len(grid[0])

    for y, row in enumerate(grid):
        top = ""
        mid = ""
        for x, cell in enumerate(row):
            corner = _vertex_char(grid, x, y)
            top_wall = "───" if cell & NORTH else "   "
            left_wall = "│" if cell & WEST else " "
            top += colorize(corner + top_wall, wall_color)
            left = colorize(left_wall, wall_color)

            if (x, y) == entry:
                center = colorize(" E ", "\033[32m")
            elif (x, y) == exit_pos:
                center = colorize(" S ", "\033[31m")
            elif (x, y) in active_pattern:
                center = colorize("42 ", "\033[1;35m")
            elif (x, y) in path_cells:
                center = colorize(" * ", "\033[33m")
            else:
                center = "   "

            mid += f"{left}{center}"

        right_corner = _vertex_char(grid, width, y)
        right_wall = "│" if row[-1] & EAST else " "
        top += colorize(right_corner, wall_color)
        mid += colorize(right_wall, wall_color)
        print(top)
        print(mid)

    bottom = ""
    for x, cell in enumerate(grid[-1]):
        corner = _vertex_char(grid, x, height)
        bottom_wall = "───" if cell & SOUTH else "   "
        bottom += colorize(corner + bottom_wall, wall_color)
    bottom += colorize(_vertex_char(grid, width, height), wall_color)
    print(bottom)


if __name__ == "__main__":
    width = 11
    height = 9
    demo_pattern = {
        (2, 2), (2, 3), (2, 4), (3, 4), (4, 4), (4, 5), (4, 6),
        (6, 2), (7, 2), (8, 2), (8, 3), (8, 4),
        (6, 4), (7, 4), (6, 5), (6, 6), (7, 6), (8, 6),
    }

    demo_grid = [[15 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if (x, y) in demo_pattern:
                demo_grid[y][x] = 15
                continue
            walls = 0
            if y == 0 or (x, y - 1) in demo_pattern:
                walls |= NORTH
            if x == width - 1 or (x + 1, y) in demo_pattern:
                walls |= EAST
            if y == height - 1 or (x, y + 1) in demo_pattern:
                walls |= SOUTH
            if x == 0 or (x - 1, y) in demo_pattern:
                walls |= WEST
            if y == 1 and x < width - 1 and (x + 1, y) not in demo_pattern:
                walls &= ~EAST
            if (
                x == width - 2
                and y < height - 1
                and (x, y + 1) not in demo_pattern
            ):
                walls &= ~SOUTH
            demo_grid[y][x] = walls

    for y in range(height):
        for x in range(width):
            if demo_grid[y][x] & EAST and x + 1 < width:
                demo_grid[y][x + 1] |= WEST
            elif not (demo_grid[y][x] & EAST) and x + 1 < width:
                demo_grid[y][x + 1] &= ~WEST
            if demo_grid[y][x] & SOUTH and y + 1 < height:
                demo_grid[y + 1][x] |= NORTH
            elif not (demo_grid[y][x] & SOUTH) and y + 1 < height:
                demo_grid[y + 1][x] &= ~NORTH

    render_grid(
        demo_grid,
        entry=(0, 1),
        exit_pos=(9, 7),
        path="E" * 9 + "S" * 6,
        show_path=True,
        pattern_cells=demo_pattern,
        color_index=1,
    )
