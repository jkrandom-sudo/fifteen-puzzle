"""Tests for board.py."""
import random
import unittest

from board import (
    Board, IllegalMove, apply_move, find_blank, goal_grid,
    is_solvable, is_solved, neighbors, shuffled,
)


class GoalGridTest(unittest.TestCase):
    def test_3x3_goal(self):
        self.assertEqual(goal_grid(3), [[1, 2, 3], [4, 5, 6], [7, 8, 0]])

    def test_4x4_goal(self):
        g = goal_grid(4)
        self.assertEqual(g[0], [1, 2, 3, 4])
        self.assertEqual(g[3][3], 0)
        self.assertEqual(g[3][2], 15)

    def test_goal_is_solved(self):
        for n in (2, 3, 4, 5):
            self.assertTrue(is_solved(goal_grid(n)))


class FindBlankTest(unittest.TestCase):
    def test_blank_at_corner(self):
        self.assertEqual(find_blank(goal_grid(4)), (3, 3))

    def test_blank_after_move(self):
        g = apply_move(goal_grid(3), "d")  # slide tile down: blank moves up
        self.assertEqual(find_blank(g), (1, 2))


class IsSolvableTest(unittest.TestCase):
    def test_goal_solvable(self):
        self.assertTrue(is_solvable(goal_grid(3)))
        self.assertTrue(is_solvable(goal_grid(4)))

    def test_known_unsolvable_4x4(self):
        # Famous unsolvable arrangement: swap last two non-blank tiles
        g = goal_grid(4)
        g[3][1], g[3][2] = g[3][2], g[3][1]  # swap 14 & 15
        self.assertFalse(is_solvable(g))

    def test_random_walk_always_solvable(self):
        rng = random.Random(0)
        for _ in range(20):
            g = shuffled(4, moves=50, rng=rng)
            self.assertTrue(is_solvable(g))


class ApplyMoveTest(unittest.TestCase):
    def test_slide_up(self):
        g = goal_grid(3)
        # blank at (2,2). 'u' = tile slides up = blank moves down. Tile is BELOW blank,
        # but blank is at last row → no tile below. So 'u' should fail.
        with self.assertRaises(IllegalMove):
            apply_move(g, "u")

    def test_slide_down_from_corner(self):
        g = goal_grid(3)
        # 'd' = tile moves down into blank (tile is above blank at (1,2))
        new = apply_move(g, "d")
        self.assertEqual(new[2][2], 6)
        self.assertEqual(new[1][2], 0)

    def test_slide_right(self):
        g = goal_grid(3)
        # 'r' = tile slides right into blank; tile is to the LEFT of blank
        new = apply_move(g, "r")
        self.assertEqual(new[2][2], 8)
        self.assertEqual(new[2][1], 0)

    def test_slide_left_blocked_at_right_edge(self):
        g = goal_grid(3)
        # 'l' = tile slides left = blank moves right. Blank is already in right column → no tile to right
        with self.assertRaises(IllegalMove):
            apply_move(g, "l")

    def test_unknown_direction(self):
        with self.assertRaises(IllegalMove):
            apply_move(goal_grid(3), "x")


class NeighborsTest(unittest.TestCase):
    def test_corner_has_two(self):
        # Blank at (2,2) of 3x3 goal: only 'd' (tile from above) and 'r' (tile from left)
        result = neighbors(goal_grid(3))
        dirs = sorted(d for d, _ in result)
        self.assertEqual(dirs, ["d", "r"])

    def test_center_has_four(self):
        g = [[1, 2, 3], [4, 0, 5], [6, 7, 8]]
        result = neighbors(g)
        self.assertEqual(len(result), 4)


class BoardTest(unittest.TestCase):
    def test_init_solved(self):
        b = Board(size=3)
        self.assertTrue(b.is_solved())
        self.assertEqual(b.moves, 0)

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            Board(size=1)
        with self.assertRaises(ValueError):
            Board(size=10)

    def test_play_increments_moves(self):
        b = Board(size=3)
        b.play("d")
        self.assertEqual(b.moves, 1)
        self.assertFalse(b.is_solved())

    def test_undo_restores(self):
        b = Board(size=3)
        b.play("d")
        b.play("r")
        self.assertEqual(b.moves, 2)
        self.assertTrue(b.undo())
        self.assertEqual(b.moves, 1)
        self.assertTrue(b.undo())
        self.assertTrue(b.is_solved())
        self.assertEqual(b.moves, 0)

    def test_undo_empty_returns_false(self):
        b = Board(size=3)
        self.assertFalse(b.undo())

    def test_shuffle_changes_grid(self):
        b = Board(size=4, rng=random.Random(0))
        b.shuffle(walk=20)
        self.assertFalse(b.is_solved())
        self.assertTrue(is_solvable(b.grid))
        self.assertEqual(b.moves, 0)

    def test_reset_to_goal(self):
        b = Board(size=3, rng=random.Random(0))
        b.shuffle(walk=20)
        b.reset()
        self.assertTrue(b.is_solved())
        self.assertEqual(b.moves, 0)
        self.assertEqual(b.history, [])

    def test_render_includes_blank_and_numbers(self):
        b = Board(size=3)
        text = b.render_text()
        self.assertIn("1", text)
        self.assertIn("8", text)
        # blank should not be the literal "0"
        self.assertNotIn("0", text)

    def test_state_tuple_hashable(self):
        b = Board(size=3)
        self.assertIsInstance(hash(b.state_tuple()), int)


if __name__ == "__main__":
    unittest.main()
