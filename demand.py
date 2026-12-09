"""Descriptive event windows. Each call is for one event/cohort, as of end-of-week.
The sales path is computed separately from optional post-purchase outcomes.
Publications and lags are measured in relative weeks, not row offsets.
"""
from dataclasses import dataclass
from typing import Tuple

from metrics import gaps, snapshot, summarize


@dataclass(frozen=True)
class Event:
    name: str
    baseline: Tuple[int, ...] = (-2, -1)
    # Tolerance after each week-end before missing sales become overdue.
    grace: int = 0

    def __post_init__(self):
        if not self.name.strip() or type(self.grace) is not int or self.grace < 0:
            raise ValueError("invalid event or grace")
        if (not self.baseline or any(type(i) is not int or i >= 0 for i in self.baseline)
                or len(set(self.baseline)) != len(self.baseline)):
            raise ValueError("distinct, negative reference weeks required")


@dataclass(frozen=True)
class Rate:
    """One pre-aggregated cohort outcome, e.g. units returned / units purchased.
    Each row = (relative measurement week, release week, numerator, denominator).
    A correction uses a NEW release week; conflicts require manual reconciliation.
    """
    event: str
    name: str
    age: int
    rows: tuple
    grace: int = 0

    def read(self, asof):
        if any(type(x) is not int or x < 0 for x in (self.age, self.grace)):
            raise ValueError("invalid age or grace")
        view = snapshot(self.rows, asof)
        if any(w != self.age or n > d for w, (n, d) in view.items()):
            raise ValueError("rate week or numerator invalid")
        if self.age not in view:
            return {"status": "gap" if asof > self.age + self.grace else "immature",
                    "rate": None}
        n, d = view[self.age]
        return {"status": "ok" if d else "empty_cohort",
                "numerator": n, "denominator": d, "rate": n / d if d else None}


def analyze(rows, asof, horizon=2, *, event=Event("Black Friday"), measures=()):
    """Compare sales through a cutoff week and attach published cohort outcomes.

    Sales rows contain the observation week, release week, promoted sales
    and control sales. The event week is zero. All weeks are relative.
    """
    if type(asof) is not int or type(horizon) is not int or horizon < 1:
        raise ValueError("expected integer cutoff and positive integer horizon")
    required = set(event.baseline).union(range(horizon + 1))
    # Filter by release BEFORE using any measured values. Unrelated weeks
    # cannot change this event. Never paper over a conflict with a newer row.
    selected = []
    for w, av, t, c in rows:
        if type(av) is not int:
            raise ValueError("invalid release week")
        if av > asof:
            continue
        if type(w) is not int:
            raise ValueError("invalid observation week")
        if w in required:
            selected.append((w, av, t, c))
    view = snapshot(selected, asof)
    missing = sorted(required.difference(view))
    late = [w for w in missing if asof > w + event.grace]
    delta = gaps(view, event.baseline)
    result = summarize(delta, horizon)
    # Preserve the trajectory. A dip followed by a rebound can have zero net payback.
    path = tuple(delta.get(w) for w in range(horizon + 1))
    result['path'] = path
    result['gross_shortfall'] = None if missing else sum(max(-v,0) for v in path[1:])
    # Keep original week-zero counts separate from adjusted demand.
    result['event_counts'] = view.get(0)
    checks = {}
    for measure in measures:
        if measure.event != event.name or not measure.name.strip() or measure.name in checks:
            raise ValueError("wrong event or duplicate metric")
        checks[measure.name] = measure.read(asof)
    # Status covers the sales window only. Each validator has its own clock.
    result.update(event=event.name, asof=asof, horizon=horizon,
                  status="gap" if late else "immature" if missing else "ok",
                  overdue=late, pending=[w for w in missing if w not in late],
                  checks=checks)
    return result
