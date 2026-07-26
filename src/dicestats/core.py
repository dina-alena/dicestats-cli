"""Dice notation parsing, seeded rolling, and ASCII histogram rendering."""

from __future__ import annotations

import random
import re

DICE_PATTERN = re.compile(r"^(?P<count>\d{1,3})d(?P<sides>\d{1,3})$")
MIN_SIDES = 2
MAX_SIDES = 1000
MAX_DICE = 100
BAR_CHAR = "#"
MAX_BAR_WIDTH = 40


class DiceError(ValueError):
    """Raised when a dice expression or roll request is invalid."""


def parse_spec(text):
    """Turn a string such as ``3d6`` into a (count, sides) pair."""
    match = DICE_PATTERN.match(str(text).strip().lower())
    if not match:
        raise DiceError("expected NdS notation such as 3d6, got {0!r}".format(text))
    count = int(match.group("count"))
    sides = int(match.group("sides"))
    if count < 1 or count > MAX_DICE:
        raise DiceError("dice count must be between 1 and {0}".format(MAX_DICE))
    if sides < MIN_SIDES or sides > MAX_SIDES:
        raise DiceError(
            "sides must be between {0} and {1}".format(MIN_SIDES, MAX_SIDES)
        )
    return count, sides


def format_spec(count, sides):
    """Render a (count, sides) pair back to NdS form."""
    return "{0}d{1}".format(count, sides)


def roll_once(rng, count, sides):
    """Roll ``count`` dice with ``sides`` faces and return the total."""
    return sum(rng.randint(1, sides) for _ in range(count))


def roll_many(spec, rolls, seed=None):
    """Roll the expression ``spec`` ``rolls`` times with an optional seed."""
    count, sides = parse_spec(spec)
    if rolls < 1:
        raise DiceError("rolls must be a positive integer")
    rng = random.Random(seed)
    return [roll_once(rng, count, sides) for _ in range(rolls)]


def tally(totals):
    """Count how often each total appears, sorted by total."""
    counts = {}
    for value in totals:
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def summary(totals):
    """Return the sample size, min, max, mean and median of the totals."""
    if not totals:
        raise DiceError("cannot summarise an empty roll set")
    ordered = sorted(totals)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        median = ordered[middle]
    else:
        median = (ordered[middle - 1] + ordered[middle]) / 2
    return {
        "rolls": len(totals),
        "min": ordered[0],
        "max": ordered[-1],
        "mean": round(sum(totals) / len(totals), 3),
        "median": median,
    }


def scale(counts, width=MAX_BAR_WIDTH):
    """Map raw counts onto bar lengths between 1 and ``width``."""
    if not counts:
        return {}
    peak = max(counts.values())
    if peak <= 0:
        return {value: 0 for value in counts}
    scaled = {}
    for value, count in counts.items():
        if count <= 0:
            scaled[value] = 0
        else:
            scaled[value] = max(1, round(count * width / peak))
    return scaled


def render(counts, width=MAX_BAR_WIDTH, show_percent=True):
    """Draw an ASCII histogram for a tally of dice totals."""
    if not counts:
        return "(no rolls recorded)"
    total = sum(counts.values())
    scaled = scale(counts, width)
    label_width = max(len(str(value)) for value in counts)
    rows = []
    for value in sorted(counts):
        count = counts[value]
        row = "{0} | {1}".format(
            str(value).rjust(label_width), BAR_CHAR * scaled[value]
        )
        if show_percent:
            share = (count / total * 100) if total else 0.0
            row += " {0:>5} ({1:5.1f}%)".format(count, share)
        else:
            row += " {0:>5}".format(count)
        rows.append(row)
    return "\n".join(rows)
