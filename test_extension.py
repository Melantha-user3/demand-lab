import unittest
from demand import analyze, Event, Rate
from demo import replay


class Extensions(unittest.TestCase):

    def setUp(self):
        self.rows = [(w, w, n, 100) for (w, n) in enumerate([100, 100, 150, 80, 70], -2)]

    def test_event_swap(self):
        prime = Event('Prime Day', (-4, -3), 1)
        rows = self.rows + [(-4, -4, 105, 100), (-3, -3, 105, 100)]
        returns = Rate('Prime Day', 'refund', 5, ((5, 6, 15, 150),))
        r = analyze(rows, 6, event=prime, measures=[returns])
        self.assertEqual((r['lift'], r['net'], r['checks']['refund']['rate']), (45, -15, 0.1))

    def test_gap_or_immature(self):
        self.assertEqual(analyze(self.rows, 1)['status'], 'immature')
        self.assertEqual(analyze(self.rows[:3] + self.rows[4:], 5)['overdue'], [1])
        self.assertEqual(analyze(self.rows[:3] + self.rows[4:], 3, event=Event('P', grace=2))['status'], 'immature')

    def test_nothing_before_publication(self):
        m = Rate('Black Friday', 'active', 13, ((13, 14, 35, 150), (13, 16, 39, 150)))

        def check(t):
            return analyze(self.rows, t, measures=(m,))['checks']['active']['rate']
        self.assertIsNone(check(13))
        self.assertEqual(check(14), 35 / 150)
        self.assertEqual(check(16), 39 / 150)

    def test_no_label_leakage(self):
        examples = list(replay())
        self.assertEqual(len({row[1:] for row in examples if row[1] == 0}), 1)
        self.assertEqual(len({row[1:] for row in examples if row[1] == 2 and row[4] == 50}), 1)
        self.assertEqual(len({row[-1] for row in examples if row[1] == 14 and row[4] == 50}), 3)

    def test_outside_window(self):
        self.assertEqual(analyze(self.rows, 5), analyze(self.rows + [(4, 5, 1, 2), (4, 5, 2, 1)], 5))

    def test_invalid_rate(self):
        for m in (Rate('Black Friday', 'a', 2, ((2, 2, 151, 150),)), Rate('Other', 'b', 2, ())):
            with self.assertRaises(ValueError):
                analyze(self.rows, 3, measures=[m])

    def test_no_zero_fill(self):
        r = analyze(self.rows, 3, measures=[Rate('Black Friday', 'u', 2, ((2, 2, 0, 0),))])
        self.assertEqual(r['checks']['u'], dict(status='empty_cohort', rate=None, numerator=0, denominator=0))

    def test_baseline(self):
        for base in [(), (-1, -1), (-1, 0), (-1, 2)]:
            with self.assertRaises(ValueError):
                Event('a', base)

    def test_multiple_outcomes(self):
        m = Rate('Black Friday', 'a', 1, ())
        with self.assertRaises(ValueError):
            analyze(self.rows, 2, measures=[m, m])

    def test_dip_rebound(self):
        from test_metrics import series
        (r, s) = [analyze(series(100, 100, 150, *post), 2) for post in [(50, 150), (100, 100)]]
        self.assertEqual((r['net'], r['payback']), (s['net'], s['payback']))
        self.assertEqual((r['gross_shortfall'], s['gross_shortfall']), (50, 0))

    def test_future_invariance(self):
        import random
        rng = random.Random(271)
        for _ in range(250):
            t = rng.randrange(3)
            rows = self.rows + [(rng.randrange(-2, 3), t + 1, rng.randrange(1000), rng.randrange(1000))]
            rng.shuffle(rows)
            self.assertEqual(analyze(rows, t), analyze(self.rows, t))


if __name__ == '__main__':
    unittest.main()
