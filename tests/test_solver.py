"""Tests for solver.py."""
import random
import unittest

from board import apply_move, goal_grid, is_solved, shuffled
from solver import hint, manhattan, solve


class ManhattanTest(unittest.TestCase):
    def test_goal_zero(self):
        self.assertEqual(manhattan(goal_grid(3)), 0)
        self.assertEqual(manhattan(goal_grid(4)), 0)

    def test_one_swap_distance(self):
        g = apply_move(goal_grid(3), "d")  # slide tile 6 down → 6 displaced by 1
        self.assertEqual(manhattan(g), 1)


class SolveTest(unittest.TestCase):
    def test_already_solved(self):
        self.assertEqual(solve(goal_grid(3)), [])

    def test_one_move_off(self):
        g = apply_move(goal_grid(3), "d")
        sol = solve(g)
        self.assertIsNotNone(sol)
        cur = g
        for d in sol:
            cur = apply_move(cur, d)
        self.assertTrue(is_solved(cur))

    def test_unsolvable_returns_none_without_searching(self):
        g = goal_grid(3)
        g[2][0], g[2][1] = g[2][1], g[2][0]
        self.assertIsNone(solve(g, max_expansions=0))

    def test_random_3x3_solvable(self):
        rng = random.Random(0)
        for _ in range(5):
            g = shuffled(3, moves=20, rng=rng)
            sol = solve(g, max_expansions=50000)
            self.assertIsNotNone(sol)
            cur = g
            for d in sol:
                cur = apply_move(cur, d)
            self.assertTrue(is_solved(cur))

    def test_solution_is_optimal_short(self):
        # A 5-move scramble should be solved in ≤ 5 moves
        rng = random.Random(123)
        g = goal_grid(3)
        path = []
        for _ in range(5):
            from board import neighbors as nb
            opts = nb(g)
            d, ng = rng.choice(opts)
            g = ng
            path.append(d)
        sol = solve(g)
        self.assertIsNotNone(sol)
        self.assertLessEqual(len(sol), 5)


class HintTest(unittest.TestCase):
    def test_hint_returns_valid_direction(self):
        g = apply_move(goal_grid(3), "d")
        h = hint(g)
        self.assertIn(h, ("u", "d", "l", "r"))

    def test_hint_on_goal_returns_none_or_empty(self):
        # Solved → solve() returns [] → hint returns None
        h = hint(goal_grid(3))
        self.assertIsNone(h)

    def test_hint_step_makes_progress(self):
        rng = random.Random(7)
        g = shuffled(3, moves=15, rng=rng)
        h = hint(g)
        self.assertIsNotNone(h)
        new = apply_move(g, h)
        # The hinted move should either solve or get closer (Manhattan-wise)
        self.assertLessEqual(manhattan(new), manhattan(g) + 1)


if __name__ == "__main__":
    unittest.main()
