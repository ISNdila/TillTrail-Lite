# summary.py
# ---------------------------------------------------------------------------
# Builds the 30-day "Proof of Trading" summary and its plain-text version
# (the text the owner can copy and paste into a message).
# ---------------------------------------------------------------------------

from datetime import date, timedelta

from constants import money
from models import Business
from readiness import ReadinessCalculator
from results import ProofSummary


class SummaryBuilder:
    STATEMENT = "Self-recorded and unaudited"   # honest label required on every summary

    @classmethod
    def build(cls, manager, today: date) -> ProofSummary | None:
        """Return the summary for the last 30 days, or None if there is no live entry at all."""
        if not any(not t.voided for t in manager.transactions):   # nothing recorded (or all voided)
            return None
        start = today - timedelta(days=ReadinessCalculator.WINDOW_DAYS - 1)   # 30-day window incl. today
        t = manager.totals(start.isoformat(), today.isoformat())
        avg = t.sales_cents // t.days_with_entries if t.days_with_entries else 0  # avoid divide-by-zero
        score = ReadinessCalculator.compute(manager, today)       # None until 7 days of data
        return ProofSummary(start.isoformat(), today.isoformat(), t.sales_cents,
                            t.expenses_cents, t.profit_cents, t.days_with_entries, avg,
                            score.score if score else 0, cls.STATEMENT)

    @staticmethod
    def as_text(s: ProofSummary, business: Business | None = None) -> str:
        """Plain-text version for pasting into WhatsApp/SMS/e-mail."""
        lines = ["TillTrail Lite: Proof of Trading"]
        if business:
            lines += [
                f"{business.business_name} ({business.business_type})",
                f"Owner: {business.owner_name}",
                f"Trading since: {business.start_date}",
            ]
        lines += [
            f"Period: {s.period_start} to {s.period_end}",
            f"Sales: {money(s.sales_cents)}",
            f"Expenses: {money(s.expenses_cents)}",
            f"Net: {money(s.net_cents)}",
            f"Days with entries: {s.active_days} of {ReadinessCalculator.WINDOW_DAYS}",
            f"Average sales per trading day: {money(s.avg_daily_sales_cents)}",
            f"Readiness score (indicative): {s.readiness_score}/100",
            s.statement,
        ]
        return "\n".join(lines)      # one item per line (the original joined with "" and ran everything together)