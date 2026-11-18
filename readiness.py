# readiness.py
# ---------------------------------------------------------------------------
# Computes the indicative 0-100 "funding readiness" score.
#   Consistency   (50 pts): days with entries in the last 30 days
#   History       (30 pts): days since first entry, full marks at 90 days
#   Profitability (20 pts): net profit over the last 30 days is above zero
# The score is a self-recorded indicator only; it is not a credit score.
# ---------------------------------------------------------------------------

from datetime import date, timedelta

from results import ReadinessScore


class ReadinessCalculator:
    MIN_DAYS = 7               # below this many days of data we show "keep recording" instead of a score
    WINDOW_DAYS = 30           # length of the recent-activity window
    FULL_HISTORY_DAYS = 90     # history points reach their maximum here

    @staticmethod
    def days_of_data(manager, today: date) -> int:
        """Number of calendar days from the first live entry to today, inclusive (0 if no entries)."""
        first = manager.first_entry_date()
        return 0 if first is None else (today - first).days + 1

    @classmethod
    def compute(cls, manager, today: date) -> ReadinessScore | None:
        """Return the score, or None when there are fewer than MIN_DAYS days of data."""
        first = manager.first_entry_date()
        if first is None or cls.days_of_data(manager, today) < cls.MIN_DAYS:
            return None
        # Totals for the last 30 days INCLUDING today (today minus 29 days .. today).
        t = manager.totals(
            (today - timedelta(days=cls.WINDOW_DAYS - 1)).isoformat(),
            today.isoformat(),
        )
        since = (today - first).days                                   # whole days since the first entry
        consistency_pts = round(50 * t.days_with_entries / cls.WINDOW_DAYS)
        history_pts = round(30 * min(since, cls.FULL_HISTORY_DAYS) / cls.FULL_HISTORY_DAYS)
        profit_pts = 20 if t.profit_cents > 0 else 0

        # Each part as a 0..1 ratio so we can find the weakest one.
        ratios = {
            "consistency": consistency_pts / 50,
            "history": history_pts / 30,
            "profit": profit_pts / 20,
        }
        weakest = min(ratios, key=lambda name: ratios[name])           # lambda avoids the type-checker warning
        if ratios[weakest] >= 1:
            tip = "Great work. Keep recording every day you trade."
        elif weakest == "consistency":
            tip = "Record something every day you trade, even small sales."
        elif weakest == "history":
            tip = (f"Keep recording every trading day. In {cls.FULL_HISTORY_DAYS - since} "
                   f"more days your history reaches full points.")
        else:
            tip = "Costs were higher than sales this month. Check your biggest costs."
        return ReadinessScore(consistency_pts + history_pts + profit_pts,
                              consistency_pts, history_pts, profit_pts, tip)