"""Write a generated maze and its solution to an output file."""

from typing import Protocol


class MazeLike(Protocol):
    """Minimal interface expected from a MazeGenerator instance."""

    grid: list[list[int]]
    entry: tuple[int, int]
    exit: tuple[int, int]
    path: str


def write_maze(maze: MazeLike, output_path: str) -> None:
    """Write the maze grid, coordinates, and shortest path to a file.

    Args:
        maze: Generated maze object exposing grid, entry, exit, and path.
        output_path: Destination file path.

    Raises:
        OSError: If the file cannot be opened or written.
        ValueError: If the maze grid is empty or has wall bits outside 0..15.
    """
    if not maze.grid or not maze.grid[0]:
        raise ValueError("Maze grid must not be empty.")

    lines: list[str] = []
    for row in maze.grid:
        encoded_cells: list[str] = []
        for cell in row:
            if not 0 <= cell <= 15:
                raise ValueError(f"Wall bitmask out of range 0..15: {cell}")
            encoded_cells.append(f"{cell:x}")
        lines.append("".join(encoded_cells) + "\n")

    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
        f.write("\n")
        f.write(f"{maze.entry[0]},{maze.entry[1]}\n")
        f.write(f"{maze.exit[0]},{maze.exit[1]}\n")
        f.write(f"{maze.path}\n")
