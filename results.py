# results.py
# ---------------------------------------------------------------------------
# Small, passive "result" containers returned by the business-logic layer.
# They hold numbers only; they contain no behaviour.
# ---------------------------------------------------------------------------

from dataclasses import dataclass  # auto-generates __init__/__repr__/__eq__


@dataclass
class PeriodTotals:
    """Totals for a date range, produced by TransactionManager.totals()."""
    sales_cents: int          # sum of all non-voided sales in the range
    expenses_cents: int       # sum of all non-voided expenses in the range
    profit_cents: int         # sales - expenses (can be negative)
    days_with_entries: int    # how many distinct calendar days have at least one live entry


@dataclass
class ReadinessScore:
    """Indicative 0-100 'funding readiness' score and its three parts."""
    score: int                # total = consistency + history + profitability
    consistency_pts: int      # out of 50: how many of the last 30 days have entries
    history_pts: int          # out of 30: how long the owner has been recording (full at 90 days)
    profitability_pts: int    # out of 20: 20 if net profit over the last 30 days is above zero
    tip: str                  # one short, friendly suggestion based on the weakest part


@dataclass
class ProofSummary:
    """Everything shown/copied on the 'Proof of Trading' screen."""
    period_start: str         # ISO date, first day of the 30-day window
    period_end: str           # ISO date, last day of the window (today)
    sales_cents: int
    expenses_cents: int
    net_cents: int            # sales - expenses
    active_days: int          # days with entries in the window
    avg_daily_sales_cents: int  # sales / active_days (0 when there are none)
    readiness_score: int      # 0 when not enough data yet
    statement: str            # disclaimer text, e.g. 'Self-recorded and unaudited'