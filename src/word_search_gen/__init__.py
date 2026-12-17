"""Generate word search grids without runtime dependencies."""

import random
from collections.abc import Iterable, Iterator
from functools import lru_cache
from itertools import groupby
from string import ascii_uppercase

N, NE, E, SE, S, SW, W, NW = (
    (-1, 0), (-1, 1), (0, 1), (1, 1),
    (1, 0), (1, -1), (0, -1), (-1, -1),
)
_VOWEL_ACCENTS = str.maketrans("ÁÉÍÓÚáéíóú", "AEIOUaeiou")
_DIRECTIONS = {
    1: (E, S),
    2: (NE, E, SE, S),
    3: (N, NE, E, SE, S, SW, W, NW),
    4: (N, NE, SE, SW, W, NW),
    5: (N, NE, SE, S, SW, W, NW),
    6: (NW, W, SW),
    7: (NE, SE, SW, NW),
    8: (N, E, S, W),
}


# Levels 1 and 8 are orthogonal only, and level 7 is diagonal only.
_DIAGONAL_PERCENT = {1: 0, 2: 25, 3: 50, 4: 60, 5: 65, 6: 75, 7: 100, 8: 0}


def _diagonal_target(count, percent):
    return (count * percent + 50) // 100


def _placement_options(size, length, direction):
    dr, dc = direction
    last = length - 1
    for row in range(size):
        if not 0 <= row + dr * last < size:
            continue
        for col in range(size):
            if 0 <= col + dc * last < size:
                cells = tuple((row + dr * step, col + dc * step) for step in range(length))
                yield row, col, cells


# Cache by direction, independent of the order in which a board tries them.
@lru_cache(maxsize=120)
def _cached_placement_options(size, length, direction):
    return tuple(_placement_options(size, length, direction))


def _along_border(row, col, dr, dc, size):
    return (dr == 0 and row in (0, size - 1)) or (
        dc == 0 and col in (0, size - 1)
    )


def _place_word(grid, word, directions, rng, direction_counts, prefer_diagonal):
    size = len(grid)
    option_source = _cached_placement_options if size <= 16 else _placement_options

    def priority(direction):
        dr, dc = direction
        return bool(dr and dc) != prefer_diagonal, direction_counts.get(direction, 0)

    # Try the least used directions first. Only relax the preference if none fit.
    best = None
    best_score = float("-inf")
    for _, group in groupby(sorted(directions, key=priority), key=priority):
        for dr, dc in group:
            for row, col, cells in option_source(size, len(word), (dr, dc)):
                overlap = 0
                for (r, c), letter in zip(cells, word):
                    current = grid[r][c]
                    if current and current != letter:
                        break
                    overlap += bool(current)
                else:
                    score = rng.random() * 4 + overlap - _along_border(row, col, dr, dc, size)
                    if score > best_score:
                        best = (row, col, dr, dc, cells)
                        best_score = score
        if best is not None:
            break
    if best is None:
        return None
    row, col, dr, dc, cells = best
    for (r, c), letter in zip(cells, word):
        grid[r][c] = letter
    return row, col, dr, dc


def _lines(grid: list[list[str]]) -> Iterator[str]:
    size = len(grid)
    yield from map("".join, grid)
    yield from map("".join, zip(*grid))
    for dr, dc in (SE, SW):
        edge = 0 if dc > 0 else size - 1
        starts = [(0, col) for col in range(size)]
        starts.extend((row, edge) for row in range(1, size))
        for row, col in starts:
            length = min(size - row, size - col if dc > 0 else col + 1)
            yield "".join(grid[row + dr * i][col + dc * i] for i in range(length))


def _occurrences(lines: list[str], word: str) -> int:
    count = 0
    for line in lines:
        start = line.find(word)
        while start >= 0:
            count += 1
            if count > 1:
                return count
            start = line.find(word, start + 1)
    return count


def _generate_candidate(words, directions, size, rng, diagonal_percent):
    grid = [[""] * size for _ in range(size)]
    placements = {}
    direction_counts = {}
    slots = min(len(words), 100)
    diagonals_left = _diagonal_target(slots, diagonal_percent)
    for word in words:
        if any(word in other or other in word for other in placements):
            continue
        # Randomize which words get the diagonal slots on each attempt.
        prefer_diagonal = rng.randrange(slots - len(placements)) < diagonals_left
        placement = _place_word(grid, word, directions, rng, direction_counts, prefer_diagonal)
        if placement is not None:
            placements[word] = placement
            dr, dc = placement[2:]
            direction_counts[dr, dc] = direction_counts.get((dr, dc), 0) + 1
            diagonals_left -= bool(dr and dc)
        if len(placements) == 100:
            break

    extra_letters = sorted(set("".join(placements)) - set(ascii_uppercase))
    blanks = [(row, col) for row in range(size) for col in range(size) if not grid[row][col]]
    rng.shuffle(blanks)
    for (row, col), letter in zip(blanks, extra_letters):
        grid[row][col] = letter
    alphabet = ascii_uppercase + "".join(extra_letters)
    for row, col in blanks[len(extra_letters):]:
        grid[row][col] = rng.choice(alphabet)

    lines = list(_lines(grid))
    lines.extend(line[::-1] for line in tuple(lines))
    placed = [word for word in placements if _occurrences(lines, word) == 1]

    directions_used = set()
    border_words = 0
    diagonal_words = 0
    for word in placed:
        row, col, dr, dc = placements[word]
        directions_used.add((dr, dc))
        diagonal_words += bool(dr and dc)
        border_words += _along_border(row, col, dr, dc, size)
    score = (
        len(placed),
        -abs(diagonal_words - _diagonal_target(len(placed), diagonal_percent)),
        len(directions_used),
        -border_words,
    )
    return score, grid, placed


def generate_grid(
    words: Iterable[str],
    *,
    level: int,
    size: int,
    rng: random.Random | None = None,
    attempts: int = 8,
    strip_accents: bool = False,
) -> tuple[list[list[str]], list[str]]:
    """Return a board and its unambiguous target words as spelled in the grid."""
    if not 5 <= size <= 50:
        raise ValueError("size must be between 5 and 50")
    if level not in _DIRECTIONS:
        raise ValueError("level must be between 1 and 8")
    if not 1 <= attempts <= 100:
        raise ValueError("attempts must be between 1 and 100")

    rng = rng if rng is not None else random.Random()
    if strip_accents:
        words = (word.translate(_VOWEL_ACCENTS) for word in words)
    candidates = [
        word for word in dict.fromkeys(words)
        if 2 <= len(word) <= size and word.isalpha() and word != word[::-1]
    ]
    _, grid, placed = max(
        (
            _generate_candidate(
                candidates,
                _DIRECTIONS[level],
                size,
                rng,
                _DIAGONAL_PERCENT[level],
            )
            for _ in range(attempts)
        ),
        key=lambda result: result[0],
    )
    return grid, placed
