"""Replay four hypothetical Black Friday tablet promotions by release week."""

import csv
import sys

from demand import Event, Rate, analyze


# Case, sales in the following two weeks, returns, devices active on days 61-90.
# Counts are stipulated inputs, not estimates or customer observations.
SCENARIOS = (
    ("A", (80, 70), 5, 120),
    ("B", (100, 100), 5, 30),
    ("C", (100, 100), 5, 120),
    ("D", (100, 100), 55, 70),
)

COLUMNS = (
    "synthetic_case", "asof", "sales_status", "lift", "net", "payback",
    "return_rate", "active_rate",
)


def replay():
    """Yield only the figures available at each of the four reporting dates."""
    for name, post, returns, active in SCENARIOS:
        event = Event("Black Friday/" + name)
        sales = [100, 100, 150, *post]
        rows = [(week, week, units, 100) for week, units in enumerate(sales, -2)]
        outcomes = (
            Rate(event.name, "returns", 5, ((5, 6, returns, 150),)),
            Rate(event.name, "active", 13, ((13, 14, active, 150),)),
        )
        for cutoff in (0, 2, 6, 14):
            result = analyze(rows, cutoff, event=event, measures=outcomes)
            yield (
                name, cutoff, result["status"], result["lift"], result["net"],
                result["payback"], result["checks"]["returns"]["rate"],
                result["checks"]["active"]["rate"],
            )


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(replay())
