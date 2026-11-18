
# ---------------------------------------------------------------------------
# History screen: every entry grouped by day, filterable (All / Sales / Costs /
# Voided). Tapping an entry opens a detail sheet from which it can be VOIDED.
# Entries are never deleted (audit trail).
# ---------------------------------------------------------------------------

from datetime import date

import flet as ft

from constants import TransactionKind, money
from theme import BRAND, BRAND_DARK, COST, COST_DARK, COST_LIGHT, COST_TINT, INK, LINE, MUTED, PAD, WHITE
from validator import ValidationError, Validator
from views.helpers import (BOLD, SEMI, STRETCH, XB, big_button, card, day_title, entry_row,
                           field, icon_tile, list_card, long_day, screen, section, text)

SALE = TransactionKind.SALE.value
EXPENSE = TransactionKind.EXPENSE.value


class HistoryView:
    # (filter key, label, optional icon). Keys 'sale'/'expense' are the lower-case kind names.
    FILTERS = [
        ("all", "All", None), ("sale", "Sales", ft.Icons.ADD),
        ("expense", "Costs", ft.Icons.REMOVE), ("voided", "Voided", ft.Icons.BLOCK),
    ]

    PAGE_SIZE = 100          # entries rendered at a time; 'Show more' adds another page (keeps 1 000 entries fast, NFR-02)

    def __init__(self, app):
        self.app = app
        self.filter = "all"                                              # currently selected filter key
        self.filter_row = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO)   # horizontally scrollable chips
        self.list = ft.Column(spacing=20, horizontal_alignment=STRETCH)  # the grouped entries
        self.sheet: ft.BottomSheet | None = None                         # the open detail sheet (if any)
        self.selected = None                                             # entry whose detail sheet is open
        self.shown = self.PAGE_SIZE                                      # how many entries are rendered (NFR-02)

    def _set_filter(self, key: str) -> None:
        self.filter = key
        self.shown = self.PAGE_SIZE                                      # restart paging for the new filter
        self._render()
        self.app.page.update()

    def _render(self) -> None:
        """Rebuild the filter chips and the entry list from the manager's data."""
        chips: list[ft.Control] = []
        for key, label, icon in self.FILTERS:
            on = key == self.filter
            items: list[ft.Control] = []
            if icon:
                items.append(ft.Icon(icon, size=14, color=WHITE if on else MUTED))
            items.append(text(label, 14, SEMI, color=WHITE if on else INK))
            chips.append(ft.Container(
                content=ft.Row(items, spacing=6, tight=True),
                height=44, padding=ft.Padding.symmetric(horizontal=16), border_radius=999,
                bgcolor=INK if on else WHITE, border=None if on else ft.Border.all(1, LINE),
                on_click=lambda e, k=key: self._set_filter(k),
            ))
        self.filter_row.controls = chips

        txs = self.app.manager.recent()                                  # newest first
        if self.filter == "voided":
            txs = [t for t in txs if t.voided]
        elif self.filter in ("sale", "expense"):
            # kind() returns 'Sale'/'Expense' so compare in lower case (original compared 'Sale' == 'sale' -> always empty)
            txs = [t for t in txs if t.kind().lower() == self.filter and not t.voided]

        if not txs:                                                      # UC-05 1a: friendly empty state
            self.list.controls = [card(ft.Column([
                icon_tile(ft.Icons.RECEIPT_LONG, MUTED, LINE, 52), text("No entries yet", 16, BOLD),
                text("Entries you record will show here.", 13, color=MUTED)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8), padding=24)]
            return

        total = len(txs)
        txs = txs[:self.shown]                                           # render only the first page (NFR-02)
        groups: dict[str, list] = {}                                     # date -> entries (dict keeps insertion order)
        for t in txs:
            groups.setdefault(t.occurred_on, []).append(t)
        blocks: list[ft.Control] = []
        for iso, items_ in groups.items():
            net = sum(t.signed_amount() for t in items_ if not t.voided)  # day net; voided entries excluded
            blocks.append(ft.Column([
                ft.Row([text(day_title(iso), 14, BOLD, expand=True),
                        text(money(net, signed=True), 12, SEMI,
                             color=BRAND_DARK if net >= 0 else COST)]),
                list_card([entry_row(t, on_click=lambda e, tx=t: self._open_detail(tx), show_date=False)
                           for t in items_]),
            ], spacing=8, horizontal_alignment=STRETCH))
        if total > self.shown:                                           # more entries exist than are on screen
            blocks.append(ft.TextButton(f"Show more ({total - self.shown} left)", icon=ft.Icons.EXPAND_MORE,
                                        on_click=self._show_more))
        self.list.controls = blocks

    def _show_more(self, _) -> None:
        """Render another page of entries."""
        self.shown += self.PAGE_SIZE
        self._render()
        self.app.page.update()

    def _open_detail(self, tx) -> None:
        """Bottom sheet with the entry's details and a Void button."""
        page = self.app.page
        self.selected = tx                                               # remembered for on_void
        is_sale = tx.kind() == SALE                                      # (original compared a string to an Enum member)
        rows: list[tuple[str, str]] = [
            ("Category", tx.category),
            ("Date", long_day(date.fromisoformat(tx.occurred_on))),
            ("Note", tx.note or "-"),
        ]
        if tx.voided:
            rows.append(("Void reason", tx.void_reason))
        details = list_card([ft.Container(ft.Row([text(k, 14, color=MUTED, expand=True),
                                                  text(v, 14, SEMI)]), padding=14) for k, v in rows])
        void_btn = big_button("Already voided" if tx.voided else "Void entry", ft.Icons.BLOCK,
                              self.on_void, bgcolor=COST_TINT, color=COST_DARK,
                              border=COST_LIGHT, height=52)
        void_btn.disabled = tx.voided                                    # cannot void twice
        self.sheet = ft.BottomSheet(
            ft.Container(
                ft.Column([
                    text("SALE" if is_sale else "COST", 12, BOLD, color=BRAND_DARK if is_sale else COST),
                    text(money(tx.amount_cents), 34, XB),
                    details,
                    ft.Row([ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=MUTED),
                            text("Made a mistake? Void it. The entry stays in your history but is "
                                 "left out of totals.", 12, color=MUTED, expand=True)],
                           vertical_alignment=ft.CrossAxisAlignment.START),
                    ft.Row([big_button("Close", None, lambda e: page.pop_dialog(), bgcolor=WHITE,
                                       color=INK, border=LINE, height=52), void_btn], spacing=12),
                ], tight=True, spacing=14, horizontal_alignment=STRETCH),
                padding=ft.Padding.only(left=PAD, right=PAD, top=4, bottom=28)),
            show_drag_handle=True, bgcolor=WHITE)
        page.show_dialog(self.sheet)                                     # Flet 1.x replacement for page.open()

    def on_void(self, _) -> None:
        """Void button handler (FSSB class diagram: HistoryView.on_void). Ask for a reason, then void (UC-06)."""
        tx = self.selected
        if tx is None:                                                   # nothing selected: ignore
            return
        page = self.app.page
        page.pop_dialog()                                                # close the detail sheet first
        reason = field(label="Reason", hint_text="e.g. Wrong amount typed", multiline=True,
                       min_lines=2, max_lines=3, max_length=120, focused_border_color=COST)

        def confirm(_):
            try:
                r = Validator.validate_reason(reason.value or "")
            except ValidationError as ex:                                # UC-06 2a: dialog stays open
                reason.error = str(ex)                                   # Flet 1.x: 'error' replaces 'error_text'
                reason.update()
                return
            try:
                self.app.manager.void(tx.id, r)                       # (original used tx.id, which does not exist)
            except ValidationError as ex:                                # e.g. entry already voided
                page.pop_dialog()
                self.app.toast(str(ex), error=True)
                return
            except OSError:                                              # UC-06 3a: disk failure, nothing changed
                page.pop_dialog()
                self.app.toast("Could not save. The entry was not voided.", error=True)
                return
            page.pop_dialog()
            self._render()                                               # refresh list so the entry shows as voided
            page.update()
            self.app.toast("Entry voided. Totals updated.")

        dlg = ft.AlertDialog(
            modal=True, icon=ft.Icon(ft.Icons.BLOCK, color=COST),
            title=text("Void this entry?", 20, XB),
            content=ft.Column([text("Tell us why. This is kept with the entry.", 14, color=MUTED),
                               reason], tight=True, spacing=12),
            actions=[ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()),
                     ft.FilledButton("Void", on_click=confirm,
                                     style=ft.ButtonStyle(bgcolor=COST, color=WHITE))])
        page.show_dialog(dlg)

    def build(self) -> ft.Control:
        self._render()
        count = len(self.app.manager.transactions)
        return screen([
            section(text("History", 26, XB),
                    ft.Row([ft.Icon(ft.Icons.SHIELD_OUTLINED, size=16, color=BRAND),
                            text(f"{count} entries · nothing is ever deleted", 14, color=MUTED)],
                           spacing=6), top=24, spacing=2),
            section(self.filter_row, top=12),
            section(self.list, top=16),
        ])