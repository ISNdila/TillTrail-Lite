
# ---------------------------------------------------------------------------
# "New entry" screen: record a Sale or a Cost in a few taps (target < 30 s).
# Flow: choose Sale/Cost -> type amount -> pick category -> (optional date/note) -> Save.
# ---------------------------------------------------------------------------

from datetime import date, datetime, time

import flet as ft

from constants import ExpenseKind, SalesKind, TransactionKind, money, values_of
from models import Expense, Sale
from theme import (BRAND, BRAND_DARK, BRAND_TINT, CATEGORY_ICONS, COST, COST_DARK, COST_TINT,
                   INK, LINE, MUTED, RADIUS, TAP, WHITE)
from validator import ValidationError, Validator
from views.helpers import (BOLD, SEMI, XB, big_button, field, long_day, picked_date,
                           screen, section, text)

SALE = TransactionKind.SALE.value        # 'Sale'
EXPENSE = TransactionKind.EXPENSE.value  # 'Expense'


class AddEntryView:
    def __init__(self, app, kind: str = SALE):
        self.app = app                                        # AppShell (gives access to page, manager, navigate, toast)
        # Accept 'sale', 'Sale', 'expense', 'Expense'... and normalise to the stored value.
        self.kind = EXPENSE if str(kind).strip().lower() == "expense" else SALE
        self.category: str | None = None                      # chosen category (None until the user picks one)
        self.on: date = date.today()                          # entry date, defaults to today

        self.toggle = ft.Row(spacing=4)                       # Sale | Cost switch (filled in _render)
        self.cats = ft.Row(wrap=True, spacing=8, run_spacing=8)  # category chips (wrap onto several lines)
        self.cat_error = text("Pick a category.", 12, color=COST, visible=False)
        self.amount = ft.TextField(                           # the big amount box
            hint_text="0.00", keyboard_type=ft.KeyboardType.NUMBER,
            text_align=ft.TextAlign.CENTER, text_size=40,
            text_style=ft.TextStyle(weight=XB, color=INK),
            prefix="R ", filled=True, bgcolor=WHITE, border_radius=24,
            border_width=2, focused_border_width=2,
            content_padding=ft.Padding.symmetric(vertical=20, horizontal=16),
            autofocus=True, on_submit=self.on_save,           # Enter/Done key saves too
        )
        self.note = field(label="Note (optional)", max_length=80,
                          prefix_icon=ft.Icons.STICKY_NOTE_2_OUTLINED)
        self.date_text = text(f"Today, {long_day(self.on)}", 16, ft.FontWeight.W_500, expand=True)
        self.date_hint = text("", 12, color=COST, visible=False)   # shows a date error
        self.bottom = ft.Row()                                # holds the Save button (rebuilt per kind)
        self.picker = ft.DatePicker(                          # calendar pop-up
            first_date=datetime(2000, 1, 1), last_date=datetime.now(),   # no future dates
            on_change=self._on_date,
        )

    # ------------------------------------------------------------ styling helpers
    def _accent(self) -> tuple[str, str, str]:
        """(main, tint, dark) colours: green for sales, orange for costs."""
        if self.kind == SALE:
            return BRAND, BRAND_TINT, BRAND_DARK
        return COST, COST_TINT, COST_DARK

    def _toggle_btn(self, k: str, label: str, icon) -> ft.Container:
        """One half of the Sale/Cost switch."""
        on = self.kind == k
        return ft.Container(
            content=ft.Row(
                [ft.Icon(icon, size=18, color=WHITE if on else MUTED),
                 text(label, 16, BOLD, color=WHITE if on else MUTED)],
                alignment=ft.MainAxisAlignment.CENTER, spacing=6,
            ),
            height=48, expand=True, border_radius=12,
            bgcolor=(BRAND if k == SALE else COST) if on else None,   # coloured only when selected
            on_click=lambda e: self._set_kind(k),
        )

    def _cat_chip(self, name: str) -> ft.Container:
        """A tappable category pill."""
        accent, tint, dark = self._accent()
        on = name == self.category
        return ft.Container(
            content=ft.Row(
                [ft.Icon(CATEGORY_ICONS.get(name, ft.Icons.MORE_HORIZ), size=18,
                         color=dark if on else MUTED),
                 text(name, 14, SEMI, color=dark if on else INK)],
                spacing=8, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=48, padding=ft.Padding.symmetric(horizontal=16), border_radius=999,
            bgcolor=tint if on else WHITE,
            border=ft.Border.all(2, accent if on else LINE),
            on_click=lambda e, n=name: self._pick_cat(n), ink=True,
        )

    def _render(self) -> None:
        """Rebuild every part that depends on self.kind / self.category."""
        accent, _, _ = self._accent()
        self.toggle.controls = [
            self._toggle_btn(SALE, "Sale", ft.Icons.ADD),
            self._toggle_btn(EXPENSE, "Cost", ft.Icons.REMOVE),
        ]
        names = values_of(SalesKind) if self.kind == SALE else values_of(ExpenseKind)  # (original compared a class to a class: always False)
        chips: list[ft.Control] = [self._cat_chip(n) for n in names]
        self.cats.controls = chips
        self.amount.border_color = self.amount.focused_border_color = accent
        self.amount.prefix_style = ft.TextStyle(size=28, weight=XB, color=accent)
        self.bottom.controls = [
            big_button("Save sale" if self.kind == SALE else "Save cost",
                       ft.Icons.CHECK, self.on_save, bgcolor=accent)
        ]

    # ------------------------------------------------------------ event handlers
    def _set_kind(self, k: str) -> None:
        """Switch between Sale and Cost; categories differ so the choice is cleared."""
        self.kind, self.category = k, None
        self._render()
        self.app.page.update()

    def _pick_cat(self, name: str) -> None:
        self.category = name
        self.cat_error.visible = False
        self._render()                       # re-render so the chosen chip highlights
        self.app.page.update()

    def _open_picker(self, _=None) -> None:
        self.picker.value = datetime.combine(self.on, time())   # open on the currently chosen day
        self.app.page.show_dialog(self.picker)                  # Flet 1.x way (page.open() was removed)

    def _on_date(self, _) -> None:
        d = picked_date(self.picker.value)
        if d is None:                                           # dialog dismissed without a value
            return
        self.on = d
        prefix = "Today, " if d == date.today() else ""
        self.date_text.value = prefix + long_day(d)
        self.date_hint.visible = False
        self.app.page.update()

    def on_save(self, _) -> None:
        """Validate everything; show ALL problems at once; confirm large amounts; then save."""
        ok, cents = True, 0
        try:
            cents = Validator.parse_amount(self.amount.value or "")
            self.amount.error = None                              # Flet 1.x: 'error' replaces 'error_text'
        except ValidationError as ex:
            self.amount.error, ok = str(ex), False
        if not self.category:
            self.cat_error.visible, ok = True, False
        try:
            Validator.validate_date(self.on.isoformat())
            self.date_hint.visible = False
        except ValidationError as ex:
            self.date_hint.value, self.date_hint.visible, ok = str(ex), True, False
        if not ok:
            self.app.page.update()                                # show the errors, keep the form as typed
            return
        if cents > Validator.CONFIRM_ABOVE_CENTS:                 # > R100 000: ask first
            self._confirm_large(cents)
        else:
            self._commit(cents)

    def _confirm_large(self, cents: int) -> None:
        """'Is R x correct?' dialog for very large amounts."""
        page = self.app.page

        def yes(_):
            page.pop_dialog()            # close the dialog
            self._commit(cents)          # then save

        dlg = ft.AlertDialog(
            modal=True,
            title=text(f"Is {money(cents)} correct?", 20, XB),
            content=text("That's a large amount. Check it before saving.", 14, color=MUTED),
            actions=[
                ft.TextButton("Edit amount", on_click=lambda e: page.pop_dialog()),
                ft.FilledButton("Yes, save", on_click=yes,
                                style=ft.ButtonStyle(bgcolor=BRAND, color=WHITE)),
            ],
        )
        page.show_dialog(dlg)

    def _commit(self, cents: int) -> None:
        """Create the entry, hand it to the manager, return home."""
        cls = Sale if self.kind == SALE else Expense
        tx = cls(cents, self.category or "", self.on.isoformat(),
                 note=(self.note.value or "").strip())            # constructor order: amount, category, date, note=
        try:
            self.app.manager.add(tx)
        except ValidationError as ex:                             # defensive: the manager re-checks the rules
            self.app.toast(str(ex), error=True)
            return
        except OSError:                                           # disk problem: keep the form so nothing is lost
            self.app.toast("Could not save. Your entry is still here, please try again.", error=True)
            return
        self.app.navigate("/home")
        self.app.toast(f"{'Sale' if self.kind == SALE else 'Cost'} of {money(cents)} saved")

    # ------------------------------------------------------------ layout
    def build(self) -> ft.Control:
        self._render()
        header = ft.Row(
            [ft.TextButton("Close", icon=ft.Icons.CLOSE,                      # NFR-03: icon paired with text
                           style=ft.ButtonStyle(color=INK, icon_color=INK),
                           on_click=lambda e: self.app.navigate("/home")),   # (original navigated to '/', which does not exist)
             text("New entry", 18, BOLD)],
            spacing=4,
        )
        toggle = ft.Container(self.toggle, padding=4, bgcolor=WHITE, border_radius=RADIUS,
                              border=ft.Border.all(1, LINE))
        date_row = ft.Container(                                  # (original left this Row empty, so there was no date control)
            content=ft.Row(
                [ft.Icon(ft.Icons.CALENDAR_MONTH_OUTLINED, color=MUTED),
                 self.date_text,
                 text("Change", 14, SEMI, color=BRAND)],
                spacing=12,
            ),
            height=TAP, padding=ft.Padding.symmetric(horizontal=16), bgcolor=WHITE,
            border_radius=RADIUS, border=ft.Border.all(1, LINE),
            on_click=self._open_picker, ink=True,
        )
        return screen(
            [
                ft.Container(header, padding=ft.Padding.only(left=4, top=8)),
                section(toggle, top=8),
                section(text("How much?", 14, SEMI, color=MUTED, text_align=ft.TextAlign.CENTER),
                        self.amount,
                        text("Rand, up to 2 decimals", 12, color=MUTED, text_align=ft.TextAlign.CENTER),
                        top=24),
                section(text("Category", 14, SEMI), self.cats, self.cat_error, top=20),
                section(text("Date", 14, SEMI), date_row, self.date_hint, top=20),
                section(self.note, top=20),
            ],
            bottom=self.bottom,
        )