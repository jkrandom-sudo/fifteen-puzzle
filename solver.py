"""15-puzzle solver — A* with Manhattan-distance heuristic.

For small boards (size ≤ 4 with moderate scrambles) this finds an optimal
solution. For larger boards the same algorithm still works but search may be
slow — the game uses it only for short hints (one-step or limited expansion).
"""
import heapq
from typing import List, Optional, Tuple

from board import (
    DIRECTIONS, apply_move, find_blank, goal_grid, is_solvable, is_solved,
)


def manhattan(grid: List[List[int]]) -> int:
    size = len(grid)
    total = 0
    for r in range(size):
        for c in range(size):
            v = grid[r][c]
            if v == 0:
                continue
            target_r, target_c = divmod(v - 1, size)
            total += abs(r - target_r) + abs(c - target_c)
    return total


def _grid_key(grid: List[List[int]]) -> Tuple:
    return tuple(v for row in grid for v in row)


def solve(grid: List[List[int]], max_expansions: int = 200_000) -> Optional[List[str]]:
    """Return a list of move directions that solves `grid`, or None.

    `max_expansions` bounds the search so the hint command can't hang on a
    large hard board. Returns None if the bound is hit without a solution.
    """
    if is_solved(grid):
        return []
    if not is_solvable(grid):
        return None
    start_key = _grid_key(grid)
    h0 = manhattan(grid)
    counter = 0
    open_heap: List[Tuple[int, int, int, Tuple, List[str]]] = []
    heapq.heappush(open_heap, (h0, counter, 0, start_key, []))
    closed = {start_key: 0}
    expansions = 0
    size = len(grid)
    while open_heap:
        f, _, g, key, path = heapq.heappop(open_heap)
        if closed.get(key, -1) < g:
            continue
        # Reconstruct grid from key
        cur = [list(key[i * size:(i + 1) * size]) for i in range(size)]
        if is_solved(cur):
            return path
        expansions += 1
        if expansions > max_expansions:
            return None
        br, bc = find_blank(cur)
        for d, (dr, dc) in DIRECTIONS.items():
            tr, tc = br - dr, bc - dc
            if not (0 <= tr < size and 0 <= tc < size):
                continue
            # Skip the move that just undid the previous one
            if path and d == _opposite(path[-1]):
                continue
            new = [row[:] for row in cur]
            new[br][bc], new[tr][tc] = new[tr][tc], new[br][bc]
            nkey = _grid_key(new)
            ng = g + 1
            if closed.get(nkey, 10**9) <= ng:
                continue
            closed[nkey] = ng
            nh = manhattan(new)
            counter += 1
            heapq.heappush(open_heap, (ng + nh, counter, ng, nkey, path + [d]))
    return None


_OPP = {"u": "d", "d": "u", "l": "r", "r": "l"}


def _opposite(d: str) -> str:
    return _OPP[d]


def hint(grid: List[List[int]], max_expansions: int = 80_000) -> Optional[str]:
    """Return the first move of an optimal-ish solution (or None on timeout)."""
    sol = solve(grid, max_expansions=max_expansions)
    if not sol:
        return None
    return sol[0]
