# views/summary_view.py
# ---------------------------------------------------------------------------
# "Proof of Trading" screen: 30-day summary card, funding-readiness breakdown
# (UC-07) and a button that copies a text version to the clipboard (UC-08).
# The app never sends data anywhere; the owner pastes the text themselves.
# ---------------------------------------------------------------------------

from datetime import date, timedelta

import flet as ft

from constants import TransactionKind, money
from readiness import ReadinessCalculator
from results import ProofSummary
from summary import SummaryBuilder
from theme import (BRAND, BRAND_DEEP, BRAND_LIGHT, BRAND_TINT, COST, GOLD, GOLD_INK, GOLD_TINT,
                   LINE, MUTED, PAD, PAPER, RADIUS, TAP, WHITE)
from views.helpers import (BOLD, SEMI, XB, big_button, card, icon_tile, pill, screen, section, text)


class SummaryView:
    def __init__(self, app):
        self.app = app

    @staticmethod
    def _factor(icon, name: str, pts: int, max_pts: int, color: str, tint: str, note: str) -> ft.Column:
        """One readiness factor: icon + name + 'pts/max' + progress bar + explanation."""
        return ft.Column([
            ft.Row([ft.Icon(icon, size=18, color=color), text(name, 14, SEMI, expand=True),
                    text(f"{pts}/{max_pts}", 14, BOLD)], spacing=8),
            ft.Container(ft.ProgressBar(value=pts / max_pts, color=color, bgcolor=tint, bar_height=10),
                         border_radius=8, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
            text(note, 12, color=MUTED)], spacing=6)

    @staticmethod
    def _stat(icon, color: str, label: str, value: str) -> ft.Container:
        """One label/value row inside the summary card."""
        return ft.Container(
            ft.Row([ft.Icon(icon, size=18, color=color), text(label, 15, color=MUTED, expand=True),
                    text(value, 15, BOLD)], spacing=10),
            height=TAP, padding=ft.Padding.symmetric(horizontal=PAD))

    async def _copy(self, summary: ProofSummary) -> None:
        """Copy the text summary. Flet 1.x: the clipboard is an async service (page.set_clipboard was removed)."""
        await self.app.clipboard.set(SummaryBuilder.as_text(summary, self.app.manager.business))
        self.app.toast("Summary copied. Paste it into a message.")

    def build(self) -> ft.Control:
        m, b, today = self.app.manager, self.app.manager.business, date.today()
        assert b is not None, "SummaryView requires a business (setup must be complete)"
        s = SummaryBuilder.build(m, today)
        start = today - timedelta(days=ReadinessCalculator.WINDOW_DAYS - 1)
        header = section(text("Proof of Trading", 26, XB),
                         text(f"Last 30 days · {start.day} {start:%b} – {today.day} {today:%b %Y}",
                              14, color=MUTED), top=24, spacing=2)

        if s is None:                                            # UC-08 1a: nothing recorded yet
            return screen([header, section(card(ft.Column([
                icon_tile(ft.Icons.RECEIPT_LONG, MUTED, LINE, 52),
                text("Record some trading first", 16, BOLD),
                text("Your summary appears once you have entries.", 13, color=MUTED),
                ft.Row([big_button("Record a sale", ft.Icons.ADD,
                                   lambda e: self.app.navigate("/add", kind=TransactionKind.SALE.value))])],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10), padding=24))])

        top = ft.Container(ft.Column([
            ft.Row([ft.Icon(ft.Icons.RECEIPT_LONG, size=14, color=BRAND_LIGHT),
                    text("TRADING SUMMARY", 12, SEMI, color=BRAND_LIGHT)], spacing=6),
            ft.Container(height=6),
            text(b.business_name, 20, XB, color=WHITE),
            text(f"{b.owner_name} · {b.business_type}", 14, color=BRAND_LIGHT),
            ft.Container(height=12),
            text("Net profit, 30 days", 12, color=BRAND_LIGHT),
            text(money(s.net_cents), 32, XB, color=WHITE)], spacing=2),
            padding=PAD, bgcolor=BRAND_DEEP)

        stats = [
            self._stat(ft.Icons.TRENDING_UP, BRAND, "Sales", money(s.sales_cents)),
            self._stat(ft.Icons.TRENDING_DOWN, COST, "Expenses", money(s.expenses_cents)),
            self._stat(ft.Icons.EVENT_AVAILABLE, BRAND, "Days with entries", f"{s.active_days} of 30"),
            self._stat(ft.Icons.PAYMENTS_OUTLINED, GOLD, "Avg daily sales", money(s.avg_daily_sales_cents)),
            self._stat(ft.Icons.SPEED, GOLD, "Readiness score", f"{s.readiness_score} / 100"),
        ]
        rows: list[ft.Control] = []                              # interleave dividers between the stat rows
        for i, r in enumerate(stats):
            if i:
                rows.append(ft.Divider(height=1, thickness=1, color=LINE))
            rows.append(r)
        statement = ft.Container(
            ft.Row([ft.Icon(ft.Icons.EDIT_NOTE, color=MUTED), text(s.statement, 14, SEMI)], spacing=8),
            margin=ft.Margin.only(left=16, right=16, bottom=16, top=4), padding=12,
            bgcolor=PAPER, border_radius=12, border=ft.Border.all(1, "#C9D3CF"))
        card_items: list[ft.Control] = [top, *rows, statement]
        summary_card = card(ft.Column(card_items, spacing=0), padding=0, radius=24)

        # ---- Funding readiness (UC-07)
        score = ReadinessCalculator.compute(m, today)
        first = m.first_entry_date()
        if score is None or first is None:                       # fewer than 7 days of data
            days = ReadinessCalculator.days_of_data(m, today)
            need = ReadinessCalculator.MIN_DAYS - days
            readiness_body = card(ft.Column([
                text(f"Keep recording: {need} more day{'s' if need != 1 else ''} needed", 15, BOLD),
                ft.Container(ft.ProgressBar(value=days / ReadinessCalculator.MIN_DAYS, color=GOLD,
                                            bgcolor=GOLD_TINT, bar_height=10),
                             border_radius=8, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
                text("Your score appears after 7 days of records.", 12, color=MUTED)], spacing=10),
                padding=20, radius=24)
        else:
            t30 = m.totals(start.isoformat(), today.isoformat())
            since = (today - first).days
            ring = ft.Stack(
                [ft.ProgressRing(value=score.score / 100, width=104, height=104, stroke_width=11,
                                 color=GOLD, bgcolor=GOLD_TINT),
                 ft.Container(ft.Column([text(str(score.score), 30, XB), text("of 100", 12, color=MUTED)],
                                        spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        alignment=ft.MainAxisAlignment.CENTER),
                              width=104, height=104, alignment=ft.Alignment.CENTER)],
                width=104, height=104)
            readiness_body = card(ft.Column([
                ft.Row([ring, text("Based on how often you record, how long you've recorded and "
                                   "whether you made a profit.", 13, color=MUTED, expand=True)],
                       spacing=20),
                ft.Container(height=4),
                self._factor(ft.Icons.CALENDAR_VIEW_MONTH, "Consistency", score.consistency_pts, 50,
                             BRAND, BRAND_TINT, f"Recorded on {t30.days_with_entries} of the last 30 days"),
                self._factor(ft.Icons.HOURGLASS_BOTTOM, "History", score.history_pts, 30, GOLD,
                             GOLD_TINT, f"{since} days since your first entry (full points at 90)"),
                self._factor(ft.Icons.SAVINGS_OUTLINED, "Profitability", score.profitability_pts, 20,
                             BRAND, BRAND_TINT,
                             "Net profit over 30 days is above zero" if score.profitability_pts
                             else "Costs were higher than sales"),
                ft.Container(ft.Row([ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, color=GOLD),
                                     text(f"Tip: {score.tip}", 13, color=GOLD_INK, expand=True)],
                                    spacing=10, vertical_alignment=ft.CrossAxisAlignment.START),
                             padding=14, bgcolor=GOLD_TINT, border_radius=RADIUS),
            ], spacing=16), padding=20, radius=24)

        readiness_head = ft.Row([text("Funding readiness", 16, BOLD, expand=True),
                                 pill("INDICATIVE ONLY", "#8A5A0E", GOLD_TINT, border="#F6E2BC")])

        async def on_copy(_):
            """Async handler: Flet awaits it. (A lambda returning a coroutine would never be awaited.)"""
            await self._copy(s)

        return screen([
            header, section(summary_card, top=8),
            section(readiness_head, readiness_body, top=24),
            section(ft.Row([big_button("Copy summary", ft.Icons.CONTENT_COPY, on_copy)]),
                    text("Copies a text version you can paste into a message. "
                         "The app never sends your data.", 12, color=MUTED,
                         text_align=ft.TextAlign.CENTER), top=24),
        ])