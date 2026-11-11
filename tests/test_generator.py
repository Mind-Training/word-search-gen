import random
import unittest

from word_search_gen import generate_grid


def matches(grid, word):
    size = len(grid)
    for row in range(size):
        for col in range(size):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) == (0, 0):
                        continue
                    last = len(word) - 1
                    if not (0 <= row + last * dr < size and 0 <= col + last * dc < size):
                        continue
                    if all(
                        grid[row + i * dr][col + i * dc] == letter
                        for i, letter in enumerate(word)
                    ):
                        yield dr, dc


class GeneratorTests(unittest.TestCase):
    def test_fills_board_and_places_each_listed_word_once(self):
        words = ["CANCION", "NIÑO", "GARÇON", "FAÇANA"]
        for seed in range(20):
            grid, placed = generate_grid(words, level=3, size=13, rng=random.Random(seed))
            self.assertEqual(placed, words)
            self.assertEqual(len(grid), 13)
            self.assertTrue(all(len(row) == 13 and all(row) for row in grid))
            for word in placed:
                self.assertEqual(len(list(matches(grid, word))), 1)

    def test_difficulty_levels(self):
        allowed = {
            1: {(0, 1), (1, 0)},
            2: {(-1, 1), (0, 1), (1, 1), (1, 0)},
            3: {(r, c) for r in (-1, 0, 1) for c in (-1, 0, 1)} - {(0, 0)},
            4: {(-1, 0), (-1, 1), (1, 1), (1, -1), (0, -1), (-1, -1)},
            5: {(-1, 0), (-1, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)},
            6: {(-1, -1), (0, -1), (1, -1)},
            7: {(-1, 1), (1, 1), (1, -1), (-1, -1)},
            8: {(-1, 0), (0, 1), (1, 0), (0, -1)},
        }
        for level, directions in allowed.items():
            with self.subTest(level=level):
                grid, placed = generate_grid(
                    ["SARDINA"], level=level, size=7, rng=random.Random(level)
                )
                self.assertEqual(placed, ["SARDINA"])
                self.assertIn(next(matches(grid, "SARDINA")), directions)

    def test_skips_invalid_duplicate_and_nonfitting_words(self):
        grid, placed = generate_grid(
            ["", "A", "AÑO", "AÑO", "ANA", "LUNA!", "MUYLARGA"],
            level=1,
            size=5,
            rng=random.Random(2),
        )
        self.assertEqual(placed, ["AÑO"])
        self.assertEqual(len(list(matches(grid, "AÑO"))), 1)

    def test_returns_filled_board_when_nothing_fits(self):
        grid, placed = generate_grid(["LARGUISIMA"], level=1, size=5, rng=random.Random(0))
        self.assertEqual(placed, [])
        self.assertTrue(all(all(row) for row in grid))

    def test_validates_size_and_level(self):
        for level, size in [(0, 13), (9, 13), (3, 4), (3, 51)]:
            with self.subTest(level=level, size=size), self.assertRaises(ValueError):
                generate_grid([], level=level, size=size)
