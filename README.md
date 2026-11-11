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
