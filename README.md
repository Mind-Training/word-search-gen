# Mindtraining Word Search Generator

Generate square word search boards using the Python standard library.

```python
from word_search_gen import generate_grid

grid, placed_words = generate_grid(["CASA", "NIÑO", "GARÇON"], level=3, size=13)
```

Pass normalized uppercase words. The generator returns a filled grid and the
words it placed that appear exactly once. Words that are invalid, do not fit, or
would be ambiguous in the finished grid are omitted. Use sizes from 5 through
50 and difficulty levels from 1 through 8. An optional `rng` accepts a
`random.Random` instance for reproducible boards.

Run the tests with `PYTHONPATH=src python -m unittest discover -s tests`.

The filler includes letters outside A–Z that occur in the placed words. When
there are enough free cells, each of those letters is added at least once as
filler. Set `strip_accents=True` to remove acute accents from vowels in both
the grid and the returned words. This option preserves Ñ, Ç, and Ü.

The generator compares eight boards by default. Set `attempts` from 1 to 100
to adjust the search. Each level keeps its allowed directions. The percentages
below are targets for the share of diagonal words, rounded to the nearest word
with ties rounded up.

| Level | Allowed directions | Diagonal target |
| --- | --- | ---: |
| 1 | → ↓ | 0% |
| 2 | ↗ → ↘ ↓ | 25% |
| 3 | ↑ ↗ → ↘ ↓ ↙ ← ↖ | 50% |
| 4 | ↑ ↗ ↘ ↙ ← ↖ | 60% |
| 5 | ↑ ↗ ↘ ↓ ↙ ← ↖ | 65% |
| 6 | ↖ ← ↙ | 75% |
| 7 | ↗ ↘ ↙ ↖ | 100% |
| 8 | ↑ → ↓ ← | 0% |

Each attempt randomizes which words get the diagonal slots. It tries the least
used directions within the preferred group first and favors intersections
away from the edges. If a word cannot fit that way, it tries the remaining
allowed directions. The final ranking prioritizes the number of unambiguous
words, then proximity to the target for those words, direction variety and
fewer words along the border. A board may miss its target or use only a subset
of the allowed directions.
