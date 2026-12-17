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

    def test_difficulty_levels(self):
        for level, directions in self.allowed.items():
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

    def test_level_three_favors_diagonals_with_short_and_long_words(self):
        words = [
            "SAL", "ARROZ", "TOMATE", "ZANAHORIA", "SOPA", "PASTA",
            "ACEITE", "MANZANA", "HUEVO", "PIMIENTA", "QUESO", "TORTILLA",
        ]
        grid, placed = generate_grid(
            sorted(words, key=len, reverse=True), level=3, size=10,
            rng=random.Random(2003), attempts=16,
        )
        self.assertCountEqual(placed, words)
        directions = [list(matches(grid, word)) for word in placed]
        self.assertTrue(all(len(match) == 1 for match in directions))
        self.assertGreaterEqual(sum(bool(dr and dc) for [(dr, dc)] in directions), 6)

    def test_diagonal_targets_and_allowed_directions_for_every_level(self):
        words = (
            "MONTAGNA SENTIERO BOSCO FIUME VALLE ROCCIA CIMA NEVE LAGO PRATO "
            "VENTO COLLINA CIELO ACQUA ERBA OMBRA PIETRA FIORE PIOGGIA SOLE"
        ).split()
        for level, expected in enumerate((0, 5, 10, 12, 13, 15, 20, 0), start=1):
            with self.subTest(level=level):
                grid, placed = generate_grid(
                    words, level=level, size=16, rng=random.Random(42)
                )
                self.assertEqual(placed, words)
                directions = [next(matches(grid, word)) for word in placed]
                self.assertEqual(sum(bool(dr and dc) for dr, dc in directions), expected)
                self.assertEqual(set(directions), self.allowed[level])

    def test_level_three_spreads_eight_words_across_eight_directions(self):
        words = "MONTAGNA SENTIERO BOSCO FIUME VALLE ROCCIA CIMA NEVE".split()
        for seed in range(10):
            with self.subTest(seed=seed):
                grid, placed = generate_grid(
                    words, level=3, size=13, rng=random.Random(seed)
                )
                self.assertEqual(placed, words)
                self.assertEqual({next(matches(grid, w)) for w in placed}, self.allowed[3])

    def test_tight_board_relaxes_target_without_adding_directions(self):
        # Five disjoint full-length words must be parallel. Level 6 only allows
        # west and two diagonals, so the only complete solution uses west.
        words = ["ABCDE", "FGHIJ", "KLMNO", "PQRST", "UVWXY"]
        grid, placed = generate_grid(
            words, level=6, size=5, rng=random.Random(123), attempts=32
        )
        self.assertEqual(placed, words)
        for word in placed:
            self.assertEqual(list(matches(grid, word)), [(0, -1)])

    def test_filler_repeats_special_letters_and_accent_stripping_preserves_them(self):
        grid, placed = generate_grid(
            ["CANÇÓ", "CIGÜEÑA"], level=3, size=10,
            rng=random.Random(42), strip_accents=True,
        )
        self.assertEqual(placed, ["CANÇO", "CIGÜEÑA"])
        letters = "".join(map("".join, grid))
        for letter in "ÇÜÑ":
            self.assertGreaterEqual(letters.count(letter), 2)
        self.assertNotIn("Ó", letters)

    def test_validates_size_and_level(self):
        for level, size in [(0, 13), (9, 13), (3, 4), (3, 51)]:
            with self.subTest(level=level, size=size), self.assertRaises(ValueError):
                generate_grid([], level=level, size=size)
