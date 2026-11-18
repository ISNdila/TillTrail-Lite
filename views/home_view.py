# views/home_view.py
# ---------------------------------------------------------------------------
# Home screen: greeting, profit card (Today / This week / This month), quick
# "+ Sale" / "+ Cost" buttons, funding-readiness teaser and the 4 most recent entries.
# ---------------------------------------------------------------------------

from datetime import date, datetime, timedelta

import flet as ft

from constants import TransactionKind, money
from readiness import ReadinessCalculator
from theme import (BRAND, BRAND_500, BRAND_DARK, BRAND_LIGHT, BRAND_TINT, COST_DARK, COST_LIGHT,
                   COST_TINT, GOLD, GOLD_TINT, LINE, MUTED, RADIUS, WHITE)
from views.helpers import (BOLD, SEMI, XB, big_button, card, entry_row, icon_tile, list_card,
                           pill, screen, section, short_day, text)


class HomeView:
    PERIODS = [("today", "Today"), ("week", "This week"), ("month", "This month")]

    def __init__(self, app):
        self.app = app
        self.period = "today"                                       # selected tab key
        self.tabs = ft.Row(spacing=4)                               # the three period tabs
        # Text controls whose .value is updated whenever the period changes.
        self.profit_label = text("", 16, ft.FontWeight.W_500, color=BRAND_LIGHT)
        self.profit_val = text("", 38, XB, color=WHITE)
        self.range_txt = text("", 12, color=BRAND_LIGHT)
        self.sales_val = text("", 18, BOLD, color=WHITE)
        self.costs_val = text("", 18, BOLD, color=WHITE)

    def _range(self) -> tuple[date, date, str, str]:
        """(start, end, headline, subtitle) for the selected period. Weeks start on Monday."""
        t = date.today()
        if self.period == "today":
            return t, t, "Profit today", f"{short_day(t)} · sales minus costs"
        if self.period == "week":
            s = t - timedelta(days=t.weekday())                     # weekday(): Monday=0
            return s, t, "Profit this week", f"{short_day(s)} - {short_day(t)} · sales minus costs"
        s = t.replace(day=1)                                        # first day of this month
        return s, t, "Profit this month", f"{s.day} - {t.day} {t:%b} · sales minus costs"

    def _refresh(self) -> None:
        """Recompute the totals and rebuild the tabs for the current period."""
        s, e, label, rng = self._range()
        tot = self.app.manager.totals(s.isoformat(), e.isoformat())
        self.profit_label.value, self.range_txt.value = label, rng
        self.profit_val.value = money(tot.profit_cents)
        self.sales_val.value = money(tot.sales_cents)
        self.costs_val.value = money(tot.expenses_cents)            # (renamed from the mismatching 'expense_cents')
        tabs: list[ft.Control] = [
            ft.Container(
                content=text(lbl, 14, SEMI, color=WHITE if key == self.period else MUTED),
                height=44, expand=True, border_radius=12, alignment=ft.Alignment.CENTER,
                bgcolor=BRAND if key == self.period else None,
                on_click=lambda _, k=key: self._set_period(k),
            )
            for key, lbl in self.PERIODS
        ]
        self.tabs.controls = tabs

    def _set_period(self, key: str) -> None:
        self.period = key
        self._refresh()
        self.app.page.update()

    @staticmethod
    def _mini(label: str, icon, value: ft.Control) -> ft.Container:
        """Small translucent 'Sales' / 'Costs' box inside the profit card."""
        return ft.Container(
            content=ft.Column(
                [ft.Row([ft.Icon(icon, size=14, color=BRAND_LIGHT), text(label, 12, color=BRAND_LIGHT)],
                        spacing=6),
                 value],
                spacing=4,
            ),
            padding=14, expand=True, border_radius=RADIUS,
            bgcolor=ft.Colors.with_opacity(0.12, WHITE),
        )

    def _readiness_teaser(self) -> ft.Container:
        """Compact funding-readiness card that links to the Proof screen."""
        m, today = self.app.manager, date.today()
        score = ReadinessCalculator.compute(m, today)               # (original wrongly passed 'self' as an extra argument)
        if score:
            value, centre, line = score.score / 100, str(score.score), "Indicative only: see your proof of trading"
        else:
            need = ReadinessCalculator.MIN_DAYS - ReadinessCalculator.days_of_data(m, today)
            value, centre = 0, "-"
            line = f"Keep recording: {need} more day{'s' if need != 1 else ''} needed"
        ring = ft.Stack(
            [ft.ProgressRing(value=value, width=48, height=48, stroke_width=5, color=GOLD, bgcolor=GOLD_TINT),
             ft.Container(content=text(centre, 14, XB), width=48, height=48, alignment=ft.Alignment.CENTER)],
            width=48, height=48,
        )
        return card(
            content=ft.Row(
                [ring,
                 ft.Column([text("Funding readiness", 15, SEMI), text(line, 12, color=MUTED)],
                           spacing=2, expand=True),
                 ft.Icon(ft.Icons.CHEVRON_RIGHT, color=MUTED)],
                spacing=16,
            ),
            ink=True, on_click=lambda e: self.app.navigate("/proof"),
        )

    def build(self) -> ft.Control:
        m = self.app.manager
        b = m.business
        assert b is not None, "HomeView requires a business (setup must be complete)"   # also satisfies the type checker
        self._refresh()
        hour = datetime.now().hour
        greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        first_name = b.owner_name.split()[0] if b.owner_name.split() else b.owner_name
        header = ft.Row(
            [ft.Column([text(f"{greet}, {first_name}", 14, color=MUTED), text(b.business_name, 22, XB)],
                       spacing=2, expand=True),
             pill("Saved on phone", MUTED, WHITE, ft.Icons.PHONE_ANDROID, border=LINE)]
        )
        tabs = ft.Container(content=self.tabs, padding=4, bgcolor=WHITE, border_radius=RADIUS,
                            border=ft.Border.all(1, LINE))
        profit = ft.Container(
            content=ft.Stack([
                ft.Container(width=160, height=160, border_radius=80, right=-40, top=-50,
                             bgcolor=ft.Colors.with_opacity(0.35, BRAND_500)),     # decorative circle
                ft.Column(
                    [self.profit_label, self.profit_val, self.range_txt, ft.Container(height=10),
                     ft.Row([self._mini("Sales", ft.Icons.TRENDING_UP, self.sales_val),
                             self._mini("Costs", ft.Icons.TRENDING_DOWN, self.costs_val)], spacing=10)],
                    spacing=4,
                ),
            ]),
            padding=20, bgcolor=BRAND_DARK, border_radius=24, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
        actions = ft.Row(
            [big_button("Sale", ft.Icons.ADD,
                        lambda e: self.app.navigate("/add", kind=TransactionKind.SALE.value), height=64),
             big_button("Cost", ft.Icons.ADD,
                        lambda e: self.app.navigate("/add", kind=TransactionKind.EXPENSE.value),
                        height=64, bgcolor=COST_TINT, color=COST_DARK, border=COST_LIGHT)],
            spacing=12,
        )
        recent = m.recent(4)                                         # four newest entries
        if recent:
            recent_block = list_card([entry_row(t) for t in recent])
        else:                                                         # first-run empty state
            recent_block = card(content=ft.Column(
                [icon_tile(ft.Icons.ADD_SHOPPING_CART, BRAND, BRAND_TINT, 52),
                 text("Record your first sale", 16, BOLD),
                 text("Tap + Sale above. It takes under 30 seconds.", 13, color=MUTED,
                      text_align=ft.TextAlign.CENTER)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8), padding=24)
        recent_head = ft.Row([
            text("Recent entries", 16, BOLD, expand=True),
            ft.TextButton("See all", icon=ft.Icons.ARROW_FORWARD, on_click=lambda e: self.app.navigate("/history")),
        ])
        return screen([
            section(header, top=20), section(tabs), section(profit, top=12), section(actions),
            section(self._readiness_teaser()), section(recent_head, recent_block, top=20, spacing=4),
        ])