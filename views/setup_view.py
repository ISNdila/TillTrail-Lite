# views/setup_view.py
# ---------------------------------------------------------------------------
# First-run "Set up your business" screen: owner name, business name, business
# type and trading start date. Shown only until a Business has been saved.
# ---------------------------------------------------------------------------

from datetime import date, datetime, time

import flet as ft

from constants import BusinessTypes, values_of
from models import Business
from theme import (BRAND, BRAND_DARK, BRAND_LIGHT, BRAND_TINT, COST, GOLD, GOLD_INK, GOLD_TINT,
                   INK, LINE, MUTED, RADIUS, TAP, TYPE_ICONS, WHITE)
from validator import ValidationError, Validator
from views.helpers import (SEMI, XB, big_button, field, long_day, picked_date, pill,
                           screen, section, text)


class SetupView:
    def __init__(self, app):
        self.app = app
        self.type_value: str | None = None                       # chosen business type (None until picked)
        self.start: date = date.today()                          # trading start date, defaults to today
        self.owner = field(label="Your name", max_length=60, prefix_icon=ft.Icons.PERSON_OUTLINE,
                           capitalization=ft.TextCapitalization.WORDS)
        self.biz = field(label="Business name", max_length=60, prefix_icon=ft.Icons.STOREFRONT_OUTLINED,
                         capitalization=ft.TextCapitalization.WORDS)
        self.type_grid = ft.Column(spacing=10)                   # two chips per row
        self.type_error = text("Pick a business type.", 12, color=COST, visible=False)
        self.date_text = text(long_day(self.start), 16, ft.FontWeight.W_500, expand=True)
        self.today_pill = pill("Today", BRAND_DARK, BRAND_LIGHT)
        self.date_hint = text("Pick an earlier date if you've been trading a while.", 12, color=MUTED)
        self.picker = ft.DatePicker(first_date=datetime(2000, 1, 1), last_date=datetime.now(),
                                    on_change=self._on_date)

    def _type_chip(self, name: str) -> ft.Container:
        """One selectable business-type card (icon + name + tick when selected)."""
        on = name == self.type_value
        return ft.Container(
            ft.Row(
                [ft.Icon(TYPE_ICONS.get(name, ft.Icons.MORE_HORIZ), size=20, color=BRAND if on else MUTED),
                 text(name, 14, SEMI, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                 ft.Icon(ft.Icons.CHECK_CIRCLE, size=18, color=BRAND, visible=on)],
                spacing=10,
            ),
            height=TAP, expand=True, padding=ft.Padding.symmetric(horizontal=14),
            border_radius=RADIUS, bgcolor=BRAND_TINT if on else WHITE,
            border=ft.Border.all(2 if on else 1, BRAND if on else LINE),
            on_click=lambda e, n=name: self._pick_type(n), ink=True,
        )

    def _render_types(self) -> None:
        """Lay the business types out two per row. Works for odd counts too (original zip() silently dropped the last)."""
        names = values_of(BusinessTypes)                         # (original sliced an Enum class, which is not allowed)
        rows: list[ft.Control] = []
        for i in range(0, len(names), 2):                        # step through the list two items at a time
            pair = names[i:i + 2]
            chips: list[ft.Control] = [self._type_chip(n) for n in pair]
            if len(pair) == 1:                                   # keep the lone chip the same width as the others
                chips.append(ft.Container(expand=True))
            rows.append(ft.Row(chips, spacing=10))
        self.type_grid.controls = rows

    def _pick_type(self, name: str) -> None:
        self.type_value = name
        self.type_error.visible = False
        self._render_types()
        self.app.page.update()

    def _open_picker(self, _=None) -> None:
        self.picker.value = datetime.combine(self.start, time())
        self.app.page.show_dialog(self.picker)                   # Flet 1.x replacement for page.open()

    def _on_date(self, _) -> None:
        d = picked_date(self.picker.value)                       # handles datetime / timezone / None safely
        if d is None:
            return
        self.start = d
        self.date_text.value = long_day(d)
        self.today_pill.visible = d == date.today()
        self.date_hint.value, self.date_hint.color = "Pick an earlier date if you've been trading a while.", MUTED
        self.app.page.update()

    def on_save(self, _) -> None:
        """Validate all four fields (showing every error at once), then save the Business."""
        ok = True
        owner = biz = start = ""                                 # defined up-front: fixes 'referenced before assignment'
        try:
            owner = Validator.validate_name(self.owner.value or "", "Your name")
            self.owner.error = None                              # Flet 1.x: 'error' replaces 'error_text'
        except ValidationError as ex:
            self.owner.error, ok = str(ex), False
        try:
            biz = Validator.validate_name(self.biz.value or "", "Business name")
            self.biz.error = None
        except ValidationError as ex:
            self.biz.error, ok = str(ex), False
        if not self.type_value:
            self.type_error.visible, ok = True, False
        try:
            start = Validator.validate_date(self.start.isoformat())
            self.date_hint.color = MUTED
        except ValidationError as ex:
            self.date_hint.value, self.date_hint.color, ok = str(ex), COST, False
        if not ok or not self.type_value:
            self.app.page.update()
            return
        try:
            self.app.manager.set_business(Business(owner, biz, self.type_value, start))
        except OSError:
            self.app.toast("Could not save. Please try again.", error=True)
            return
        self.app.navigate("/home")

    def build(self) -> ft.Control:
        self._render_types()
        logo = ft.Row(
            [ft.Container(ft.Icon(ft.Icons.RECEIPT_LONG, color=WHITE, size=22), width=40, height=40,
                          bgcolor=BRAND, border_radius=12, alignment=ft.Alignment.CENTER),
             ft.Text("TillTrail ", size=18, weight=XB, color=INK,
                     spans=[ft.TextSpan("Lite", ft.TextStyle(color=BRAND))])],
            spacing=10,
        )
        date_row = ft.Container(
            ft.Row([ft.Icon(ft.Icons.CALENDAR_MONTH_OUTLINED, color=MUTED), self.date_text, self.today_pill],
                   spacing=12),
            height=TAP, padding=ft.Padding.symmetric(horizontal=16), bgcolor=WHITE,
            border_radius=RADIUS, border=ft.Border.all(1, LINE), ink=True,
            on_click=self._open_picker,
        )
        offline = ft.Container(
            ft.Row([ft.Icon(ft.Icons.CLOUD_OFF, color=GOLD),     # (original reused the calendar icon here)
                    text("Works with no data or Wi-Fi. Your records are saved on this "
                         "phone and never sent anywhere.", 13, color=GOLD_INK, expand=True)],
                   spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
            padding=16, bgcolor=GOLD_TINT, border_radius=RADIUS,
        )
        return screen(
            [
                section(logo, ft.Container(height=16), text("Set up your business", 28, XB),
                        text("Four quick details. You only do this once.", 15, color=MUTED),
                        top=28, spacing=6),
                section(self.owner, self.biz, top=24, spacing=16),
                section(text("Business type", 14, SEMI), self.type_grid, self.type_error),
                section(text("When did you start trading?", 14, SEMI), date_row, self.date_hint),
                section(offline, top=20),
            ],
            bottom=ft.Row([big_button("Save and start", ft.Icons.CHECK, self.on_save)]),
        )