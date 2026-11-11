"""Generate word search grids without runtime dependencies."""

import random
from collections.abc import Iterable, Iterator, Sequence
from string import ascii_uppercase

N, NE, E, SE, S, SW, W, NW = (
    (-1, 0), (-1, 1), (0, 1), (1, 1),
    (1, 0), (1, -1), (0, -1), (-1, -1),
)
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


def _place_word(
    grid: list[list[str]],
    word: str,
    directions: Sequence[tuple[int, int]],
    rng: random.Random,
) -> bool:
    size = len(grid)
    # Each start and direction is tried at most once.
    candidates = list(range(size * size * len(directions)))
    rng.shuffle(candidates)
    for candidate in candidates:
        start, direction = divmod(candidate, len(directions))
        row, col = divmod(start, size)
        dr, dc = directions[direction]
        last = len(word) - 1
        if not (0 <= row + dr * last < size and 0 <= col + dc * last < size):
            continue
        cells = [(row + dr * step, col + dc * step) for step in range(len(word))]
        if all(grid[r][c] in ("", letter) for (r, c), letter in zip(cells, word)):
            for (r, c), letter in zip(cells, word):
                grid[r][c] = letter
            return True
    return False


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


def generate_grid(
    words: Iterable[str],
    *,
    level: int,
    size: int,
    rng: random.Random | None = None,
) -> tuple[list[list[str]], list[str]]:
    """Return a square board and the unambiguous words placed on it."""
    if not 5 <= size <= 50:
        raise ValueError("size must be between 5 and 50")
    if level not in _DIRECTIONS:
        raise ValueError("level must be between 1 and 8")

    rng = rng if rng is not None else random.Random()
    grid = [[""] * size for _ in range(size)]
    placed = []
    for word in dict.fromkeys(words):
        if not 2 <= len(word) <= size or not word.isalpha() or word == word[::-1]:
            continue
        if any(word in other or other in word for other in placed):
            continue
        if _place_word(grid, word, _DIRECTIONS[level], rng):
            placed.append(word)
        if len(placed) == 100:
            break

    for row in grid:
        for col, letter in enumerate(row):
            if not letter:
                row[col] = rng.choice(ascii_uppercase)

    lines = list(_lines(grid))
    lines.extend(line[::-1] for line in tuple(lines))
    return grid, [word for word in placed if _occurrences(lines, word) == 1]
