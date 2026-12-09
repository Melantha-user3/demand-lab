"""Select published observations and measure sales changes against a baseline."""
from statistics import mean


def snapshot(rows, asof):
    versions = {}
    for week, available, treated, control in rows:
        if type(available) is not int:
            raise ValueError("invalid publication week")
        if available > asof:
            continue
        if any(type(v) is not int for v in (week, treated, control)):
            raise ValueError("expected integer weeks and counts")
        if week > available or min(treated, control) < 0:
            raise ValueError("impossible vintage or negative count")
        book = versions.setdefault(week, {})
        if book.setdefault(available, (treated, control)) != (treated, control):
            raise ValueError("conflicting versions")
    return {w: book[max(book)] for w, book in versions.items()}


def gaps(view, baseline=(-2, -1)):
    if not all(w in view for w in baseline):
        return {}
    diff = {w: t - c for w, (t, c) in view.items()}
    center = mean(diff[w] for w in baseline)
    return {w: delta - center for w, delta in diff.items()}


def summarize(delta, horizon):
    lift = delta.get(0)
    net = payback = None
    window = range(horizon + 1)
    if all(w in delta for w in window):
        net = sum(delta[w] for w in window)
        if lift > 0:
            payback = min(1.0, max(0.0, 1 - net / lift))
    return dict(lift=lift, net=net, payback=payback)
