"""15-puzzle (sliding puzzle / 数字华容道) board.

N×N grid, tiles 1..N²-1 plus one blank. Slide tiles into the blank to reach the
goal layout: row-major 1, 2, ..., N²-1, blank.

The blank is represented by 0 internally.
"""
import random
from typing import List, Optional, Tuple


class IllegalMove(Exception):
    pass


def goal_grid(size: int) -> List[List[int]]:
    """Return the solved grid for `size`×`size`."""
    g = [[0] * size for _ in range(size)]
    for i in range(size * size - 1):
        r, c = divmod(i, size)
        g[r][c] = i + 1
    # Last cell is blank (0)
    return g


def find_blank(grid: List[List[int]]) -> Tuple[int, int]:
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == 0:
                return (r, c)
    raise ValueError("no blank in grid")


def is_solved(grid: List[List[int]]) -> bool:
    size = len(grid)
    return grid == goal_grid(size)


def is_solvable(grid: List[List[int]]) -> bool:
    """Standard solvability test for the (N²-1)-puzzle.

    Flatten omitting the blank, count inversions:
      * If size is odd → solvable iff inversions is even.
      * If size is even → solvable iff (inversions + blank_row_from_bottom) is odd.
    Here `blank_row_from_bottom` is 1-indexed from the bottom of the grid.
    """
    size = len(grid)
    flat = [v for row in grid for v in row if v != 0]
    inversions = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] > flat[j]:
                inversions += 1
    if size % 2 == 1:
        return inversions % 2 == 0
    blank_row = find_blank(grid)[0]
    blank_row_from_bottom = size - blank_row  # 1-indexed
    return (inversions + blank_row_from_bottom) % 2 == 1


# Direction deltas. Direction names describe TILE motion (the player slides
# a tile UP/DOWN/LEFT/RIGHT into the blank). The blank itself moves opposite.
DIRECTIONS = {
    "u": (-1, 0),  # tile moves up = blank moves down (its row +1)
    "d": (1, 0),
    "l": (0, -1),
    "r": (0, 1),
}
OPPOSITE = {"u": "d", "d": "u", "l": "r", "r": "l"}


def neighbors(grid: List[List[int]]) -> List[Tuple[str, List[List[int]]]]:
    """All possible (direction, new_grid) results from one slide."""
    size = len(grid)
    br, bc = find_blank(grid)
    out = []
    for d, (dr, dc) in DIRECTIONS.items():
        # Tile coming FROM (br - dr, bc - dc) into blank at (br, bc).
        tr, tc = br - dr, bc - dc
        if 0 <= tr < size and 0 <= tc < size:
            new = [row[:] for row in grid]
            new[br][bc], new[tr][tc] = new[tr][tc], new[br][bc]
            out.append((d, new))
    return out


def apply_move(grid: List[List[int]], direction: str) -> List[List[int]]:
    """Slide a tile in `direction`. Raises IllegalMove if no tile is there."""
    if direction not in DIRECTIONS:
        raise IllegalMove(f"unknown direction: {direction}")
    size = len(grid)
    br, bc = find_blank(grid)
    dr, dc = DIRECTIONS[direction]
    tr, tc = br - dr, bc - dc
    if not (0 <= tr < size and 0 <= tc < size):
        raise IllegalMove(f"no tile to slide {direction}")
    new = [row[:] for row in grid]
    new[br][bc], new[tr][tc] = new[tr][tc], new[br][bc]
    return new


def shuffled(size: int, moves: int = 1000, rng: Optional[random.Random] = None) -> List[List[int]]:
    """Produce a solvable shuffled grid by random walk from the goal.

    A random walk is guaranteed solvable since each step is reversible.
    """
    if rng is None:
        rng = random.Random()
    g = goal_grid(size)
    last_dir: Optional[str] = None
    for _ in range(moves):
        opts = neighbors(g)
        if last_dir is not None:
            # Avoid immediately undoing the last slide so the walk doesn't trivially loop.
            forbidden = OPPOSITE[last_dir]
            opts2 = [(d, ng) for d, ng in opts if d != forbidden]
            if opts2:
                opts = opts2
        d, ng = rng.choice(opts)
        g = ng
        last_dir = d
    if g == goal_grid(size):
        # Force at least one move so the puzzle isn't already solved
        d, g = neighbors(g)[0]
    return g


class Board:
    def __init__(self, size: int = 4, rng: Optional[random.Random] = None):
        if size < 2 or size > 6:
            raise ValueError("size must be between 2 and 6")
        self.size = size
        self.rng = rng if rng is not None else random.Random()
        self.grid: List[List[int]] = goal_grid(size)
        self.moves: int = 0
        self.history: List[str] = []

    def shuffle(self, walk: int = 200) -> None:
        self.grid = shuffled(self.size, moves=walk, rng=self.rng)
        self.moves = 0
        self.history = []

    def reset(self) -> None:
        self.grid = goal_grid(self.size)
        self.moves = 0
        self.history = []

    def play(self, direction: str) -> None:
        new = apply_move(self.grid, direction)
        self.grid = new
        self.moves += 1
        self.history.append(direction)

    def undo(self) -> bool:
        if not self.history:
            return False
        d = self.history.pop()
        opp = OPPOSITE[d]
        try:
            self.grid = apply_move(self.grid, opp)
        except IllegalMove:
            # Should not happen given we just applied the move
            self.history.append(d)
            return False
        self.moves -= 1
        return True

    def is_solved(self) -> bool:
        return is_solved(self.grid)

    def render_text(self) -> str:
        size = self.size
        width = len(str(size * size - 1))
        sep = "+" + ("-" * (width + 2) + "+") * size
        lines = [sep]
        for row in self.grid:
            cells = []
            for v in row:
                if v == 0:
                    cells.append(" " * width)
                else:
                    cells.append(str(v).rjust(width))
            lines.append("| " + " | ".join(cells) + " |")
            lines.append(sep)
        return "\n".join(lines)

    def state_tuple(self) -> Tuple:
        return tuple(tuple(row) for row in self.grid)
