"""Command line entry point for the dicestats tool."""

from __future__ import annotations

import argparse
import json
import sys

from .core import DiceError, render, roll_many, summary, tally

DEFAULT_ROLLS = 1000
DEFAULT_WIDTH = 40


def build_parser():
    """Build the argparse parser used by the CLI."""
    parser = argparse.ArgumentParser(
        prog="dicestats",
        description="Roll dice with a fixed seed and print an ASCII histogram.",
    )
    parser.add_argument("spec", help="dice expression such as 3d6")
    parser.add_argument(
        "--rolls",
        type=int,
        default=DEFAULT_ROLLS,
        help="how many times to roll (default: 1000)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="seed for the random generator",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=DEFAULT_WIDTH,
        help="widest bar in characters (default: 40)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print counts and summary statistics as JSON",
    )
    return parser


def run(args):
    """Run one report and return the text that should be printed."""
    totals = roll_many(args.spec, args.rolls, args.seed)
    counts = tally(totals)
    stats = summary(totals)
    stats["counts"] = counts
    if args.json:
        return json.dumps(stats, indent=2, sort_keys=True)
    header = "{0} x{1} (seed={2})".format(args.spec, args.rolls, args.seed)
    body = render(counts, width=args.width)
    footer = "min {min}  max {max}  mean {mean}  median {median}".format(**stats)
    return "\n".join([header, "-" * len(header), body, "", footer])


def main(argv=None):
    """Parse arguments, print the report, and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.rolls < 1:
        parser.error("--rolls must be at least 1")
    if args.width < 5:
        parser.error("--width must be at least 5")
    try:
        output = run(args)
    except DiceError as exc:
        print("dicestats: {0}".format(exc), file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
