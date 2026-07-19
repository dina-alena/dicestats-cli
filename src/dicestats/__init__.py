"""Seeded dice roll statistics with an ASCII histogram."""

from .core import (
    DiceError,
    format_spec,
    parse_spec,
    render,
    roll_many,
    summary,
    tally,
)

__all__ = [
    "DiceError",
    "format_spec",
    "parse_spec",
    "render",
    "roll_many",
    "summary",
    "tally",
]

__version__ = "0.1.0"
