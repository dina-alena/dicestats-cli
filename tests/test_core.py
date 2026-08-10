import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dicestats.core import (
    DiceError,
    format_spec,
    parse_spec,
    render,
    roll_many,
    scale,
    summary,
    tally,
)


class ParseSpecTest(unittest.TestCase):
    def test_reads_count_and_sides(self):
        self.assertEqual(parse_spec("3d6"), (3, 6))
        self.assertEqual(parse_spec(" 2D20 "), (2, 20))

    def test_rejects_missing_notation(self):
        for text in ["", "d6", "3", "3d", "abc", "3d6+2"]:
            with self.assertRaises(DiceError):
                parse_spec(text)

    def test_rejects_out_of_range_values(self):
        for text in ["0d6", "101d6", "3d1", "3d1001"]:
            with self.assertRaises(DiceError):
                parse_spec(text)

    def test_format_round_trip(self):
        self.assertEqual(format_spec(*parse_spec("4d8")), "4d8")


class RollTest(unittest.TestCase):
    def test_seed_is_reproducible(self):
        first = roll_many("3d6", 20, seed=7)
        second = roll_many("3d6", 20, seed=7)
        self.assertEqual(first, second)

    def test_totals_stay_in_range(self):
        totals = roll_many("3d6", 200, seed=11)
        self.assertEqual(len(totals), 200)
        self.assertGreaterEqual(min(totals), 3)
        self.assertLessEqual(max(totals), 18)

    def test_zero_rolls_are_rejected(self):
        with self.assertRaises(DiceError):
            roll_many("1d6", 0)


class TallyTest(unittest.TestCase):
    def test_counts_each_total(self):
        self.assertEqual(tally([3, 3, 5, 7, 7, 7]), {3: 2, 5: 1, 7: 3})

    def test_empty_tally(self):
        self.assertEqual(tally([]), {})


class SummaryTest(unittest.TestCase):
    def test_odd_sample_median(self):
        stats = summary([2, 4, 9])
        self.assertEqual(stats["median"], 4)
        self.assertEqual(stats["min"], 2)
        self.assertEqual(stats["max"], 9)
        self.assertAlmostEqual(stats["mean"], 5.0)

    def test_even_sample_median(self):
        self.assertEqual(summary([1, 2, 3, 4])["median"], 2.5)

    def test_empty_sample_is_rejected(self):
        with self.assertRaises(DiceError):
            summary([])


class RenderTest(unittest.TestCase):
    def test_peak_bar_uses_full_width(self):
        scaled = scale({3: 2, 4: 8, 5: 4}, width=20)
        self.assertEqual(scaled[4], 20)
        self.assertEqual(scaled[3], 5)

    def test_rows_follow_total_order(self):
        output = render({5: 2, 3: 6}, width=10, show_percent=False)
        rows = output.splitlines()
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[0].startswith("3 |"))
        self.assertTrue(rows[1].startswith("5 |"))

    def test_empty_counts_message(self):
        self.assertEqual(render({}), "(no rolls recorded)")
