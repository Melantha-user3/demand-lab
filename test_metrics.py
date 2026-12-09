"""The 18 sales scenarios and five invalid-input checks."""

import math
import random
import unittest

from demand import analyze


def series(*values):
    return [(week, week, units, 100) for week, units in enumerate(values, -2)]


base = series(100, 100, 150, 80, 70)
mixed = base + [(0, 1, 160, 100), (0, 7, 200, 100)]
random.Random(891).shuffle(mixed)

# Each case gives a label, sales rows, cutoff week, horizon and expected
# (lift, net, payback) values or an expected validation error.
CORE = [
    ('full reversal', base, 2, 2, (50, 0, 1)),
    ('partial', series(100, 100, 150, 80, 100), 2, 2, (50, 30, 0.4)),
    ('positive follow-up', series(100, 100, 150, 125, 100), 2, 2, (50, 75, 0)),
    ('overshoot', series(100, 100, 150, 20, 90), 2, 2, (50, -40, 1)),
    ('immature', base, 1, 2, (50, None, None)),
    ('delayed release', base[:-1] + [(2, 5, 70, 100)], 3, 2, (50, None, None)),
    ('pre event', base, -1, 2, (None, None, None)),
    ('missing baseline', base[1:], 2, 2, (None, None, None)),
    ('gap', base[:3] + base[-1:], 2, 2, (50, None, None)),
    ('no positive shock', series(100, 100, 100, 90, 90), 2, 2, (0, -20, None)),
    ('fractional baseline', series(100, 101, 151, 80, 70), 2, 2, (50.5, -0.5, 1)),
    ('nonflat control', [(-2, -2, 70, 60), (-1, -1, 120, 110), (0, 0, 190, 130), (1, 1, 80, 90), (2, 2, 50, 70)], 2, 2, (50, 0, 1)),
    ('vintage order', mixed, 2, 2, (60, 10, 5 / 6)),
    ('identical duplicate', base + base, 2, 2, (50, 0, 1)),
    ('conflict', base + [(1, 1, 21, 20)], 2, 2, ValueError),
    ('short window', base, 2, 1, (50, 30, 0.4)),
    ('long window', base + [(3, 3, 110, 100)], 3, 3, (50, 10, 0.8)),
    ('no peeking', base + [(1, 8, 80, 70), (1, 8, 71, 60)], 2, 2, (50, 0, 1)),
]

STRESS = [
    ('old conflict', base + [(1, 2, 81, 100), (1, 1, 82, 100)], 2, 2, ValueError),
    ('impossible timestamp', base[:-1] + [(2, 1, 70, 100)], 1, 2, ValueError),
    ('bad count', base + [(1, 2, -4, 90)], 2, 2, ValueError),
    ('zero horizon', base, 2, 0, ValueError),
    ('bad type', base + [(1, 2, True, 90)], 2, 2, ValueError),
]


class SalesTests(unittest.TestCase):
    """Report every case as a separate test, even when another one fails."""


def make_test(rows, cutoff, horizon, expected):
    def check(self):
        if expected is ValueError:
            with self.assertRaises(ValueError):
                analyze(list(rows), cutoff, horizon)
            return

        result = analyze(list(rows), cutoff, horizon)
        for key, value in zip(("lift", "net", "payback"), expected):
            if value is None:
                self.assertIsNone(result[key], key)
            else:
                self.assertTrue(math.isclose(result[key], value, abs_tol=1e-10), key)

    return check


for group, cases in (("core", CORE), ("stress", STRESS)):
    for label, rows, cutoff, horizon, expected in cases:
        method = "test_" + group + "_" + label.replace(" ", "_").replace("-", "_")
        setattr(SalesTests, method, make_test(rows, cutoff, horizon, expected))


if __name__ == "__main__":
    unittest.main()
