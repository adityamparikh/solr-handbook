"""Genre shares, read from the seed table in Chapter 2 so the figure can't drift from it."""
import pathlib
import re

_text = (pathlib.Path(__file__).parent.parent / "chapters/02-indexing.qmd").read_text()
SHOWS = [[c.strip() for c in row.split("|")[2:5]] for row in re.findall(r"^\| `[A-Z]+-001` .*$", _text, re.M)]
assert len(SHOWS) == 30


def share(genre):
    """Share of shows with this genre: (on Netflix, in the whole catalog)."""
    def of(rows):
        return sum(genre in r[2].split(", ") for r in rows) / len(rows)
    return of([r for r in SHOWS if r[1] == "Netflix"]), of(SHOWS)
