# views/helpers.py
# ---------------------------------------------------------------------------
# Small reusable UI building blocks (text, cards, buttons, rows...) and date
# formatting helpers shared by every screen. Keeping them here means a screen
# file only describes WHAT it shows, not how a card or button is styled.
# ---------------------------------------------------------------------------

from datetime import date, datetime, timedelta

import flet as ft

from constants import money
from theme import (BRAND, BRAND_DARK, BRAND_TINT, CATEGORY_ICONS, COST, COST_TINT, INK,
                   LINE, MUTED, PAD, PAPER, RADIUS, TAP, WHITE)

# Font weights and a layout constant used by many screens.
SEMI, BOLD, XB = ft.FontWeight.W_600, ft.FontWeight.W_700, ft.FontWeight.W_800
STRETCH = ft.CrossAxisAlignment.STRETCH   # children fill the full width of their column


# ---------------------------------------------------------------- date helpers
def short_day(d: date) -> str:
    """'Tue 18 Nov' (day number written without a leading zero)."""
    return f"{d:%a} {d.day} {d:%b}"


def long_day(d: date) -> str:
    """'Tue 18 Nov 2026'."""
    return f"{d:%a} {d.day} {d:%b} {d.year}"


def day_title(iso: str) -> str:
    """Group heading in History: 'Today · Tue 18 Nov', 'Yesterday · ...' or just the short date."""
    d, t = date.fromisoformat(iso), date.today()
    if d == t:
        return f"Today · {short_day(d)}"
    if d == t - timedelta(days=1):
        return f"Yesterday · {short_day(d)}"
    return short_day(d)


def picked_date(value) -> date | None:
    """Convert a DatePicker value to a plain date (or None if nothing usable).

    Flet may hand back a datetime, possibly timezone-aware. astimezone()
    converts an aware value to the phone's local time first, so a date picked
    in South Africa (UTC+2) can never slip back to the previous day.
    """
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            value = value.astimezone()   # convert to the device's local timezone
        return value.date()
    if isinstance(value, date):
        return value
    return None


# ---------------------------------------------------------------- basic widgets
def text(value, size=14, weight=None, color=INK, **kw) -> ft.Text:
    """Styled text. Extra keyword arguments (expand, max_lines, visible...) pass straight to ft.Text."""
    return ft.Text(value, size=size, weight=weight, color=color, **kw)


def section(*controls: ft.Control, top: int = 16, spacing: int = 8) -> ft.Container:
    """A vertical group with the standard left/right screen padding and a top gap."""
    return ft.Container(
        content=ft.Column(controls=list(controls), spacing=spacing, horizontal_alignment=STRETCH),
        padding=ft.Padding.only(left=PAD, right=PAD, top=top),
    )


def card(content, padding=16, bgcolor=WHITE, border_color=LINE, radius=RADIUS, **kw) -> ft.Container:
    """White rounded box with a thin border; used for lists, summaries and empty states."""
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=bgcolor,
        border_radius=radius,
        border=ft.Border.all(1, border_color),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,   # clip children to the rounded corners
        **kw,
    )


def icon_tile(icon, fg, bg, size: int = 44) -> ft.Container:
    """Square rounded tile with a centred icon (category badges, empty-state art)."""
    return ft.Container(
        content=ft.Icon(icon, color=fg, size=20),
        width=size, height=size, bgcolor=bg, border_radius=12,
        alignment=ft.Alignment.CENTER,
    )


def pill(label, fg, bg, icon=None, border=None) -> ft.Container:
    """Small rounded label such as 'VOIDED' or 'Saved on phone'."""
    items: list[ft.Control] = []                       # explicit type keeps the IDE happy
    if icon:
        items.append(ft.Icon(icon, size=14, color=fg))
    items.append(text(label, 11, BOLD, color=fg))
    return ft.Container(
        content=ft.Row(items, spacing=4, tight=True),
        bgcolor=bg, border_radius=999,
        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
        border=ft.Border.all(1, border) if border else None,
    )


def big_button(label, icon, on_click, bgcolor=BRAND, color=WHITE, border=None, height=TAP) -> ft.FilledButton:
    """Full-width, thumb-friendly button (>= 48px high, NFR-03)."""
    return ft.FilledButton(
        content=label, icon=icon, on_click=on_click, height=height, expand=True,
        style=ft.ButtonStyle(
            bgcolor=bgcolor, color=color, icon_color=color,
            shape=ft.RoundedRectangleBorder(radius=RADIUS),
            side=ft.BorderSide(2, border) if border else None,
            text_style=ft.TextStyle(size=16, weight=BOLD),
        ),
    )


def field(**kw) -> ft.TextField:
    """Pre-styled text field. Any argument passed in overrides the defaults below."""
    base = dict(filled=True, bgcolor=WHITE, border_radius=RADIUS, border_color=LINE,
                focused_border_color=BRAND, focused_border_width=2, text_size=16,
                cursor_color=BRAND, label_style=ft.TextStyle(color=MUTED))
    base.update(kw)                                    # caller's options win
    return ft.TextField(**base)


def screen(controls: list[ft.Control], bottom: ft.Control | None = None) -> ft.Control:
    """Scrollable screen body with an optional bar pinned to the bottom (for the main action button)."""
    items: list[ft.Control] = [*controls, ft.Container(height=24)]   # extra space so the last item is not cramped
    body = ft.Column(items, scroll=ft.ScrollMode.AUTO, expand=True,
                     spacing=0, horizontal_alignment=STRETCH)
    if bottom is None:
        return body
    bar = ft.Container(
        content=bottom, bgcolor=PAPER,
        padding=ft.Padding.only(left=PAD, right=PAD, top=8, bottom=16),
    )
    return ft.Column(controls=[body, bar], expand=True, spacing=0)


def list_card(rows: list[ft.Control]) -> ft.Container:
    """Stack rows inside one card with a divider line between them."""
    items: list[ft.Control] = []
    for i, r in enumerate(rows):
        if i:                                          # no divider before the first row
            items.append(ft.Divider(height=1, thickness=1, color=LINE))
        items.append(r)
    return card(content=ft.Column(items, spacing=0), padding=0)


def entry_row(tx, on_click=None, show_date: bool = True) -> ft.Container:
    """One ledger line: category tile, title/subtitle, signed amount. Voided entries are greyed and struck through."""
    is_sale = tx.kind() == "Sale"
    strike = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH) if tx.voided else None
    if tx.voided:
        tile = icon_tile(ft.Icons.BLOCK, MUTED, LINE)
        subtitle = f"Voided: {tx.void_reason}"
        amount = text(money(tx.amount_cents), 15, BOLD, color=MUTED, style=strike)
    else:
        tile = icon_tile(
            CATEGORY_ICONS.get(tx.category, ft.Icons.MORE_HORIZ),     # fall back to '...' for unknown categories
            BRAND if is_sale else COST, BRAND_TINT if is_sale else COST_TINT,
        )
        meta = ["Sale" if is_sale else "Cost"]
        if show_date:
            d = date.fromisoformat(tx.occurred_on)                    # (original had a typo: occured_on)
            meta.append("Today" if d == date.today() else short_day(d))
        if tx.note:
            meta.append(tx.note)
        subtitle = " · ".join(meta)
        amount = text(money(tx.signed_amount(), signed=True), 15, BOLD,
                      color=BRAND_DARK if is_sale else COST)

    title_items: list[ft.Control] = [
        text(tx.category, 15, SEMI, color=MUTED if tx.voided else INK, style=strike)
    ]
    if tx.voided:
        title_items.append(pill("VOIDED", WHITE, INK))
    title = ft.Row(title_items, spacing=8)                            # (original had a typo: sapcing)

    return ft.Container(
        ft.Row(
            [
                tile,
                ft.Column([title, text(subtitle, 12, color=MUTED, max_lines=1,
                                       overflow=ft.TextOverflow.ELLIPSIS)],
                          spacing=2, expand=True),
                amount,
            ],
            spacing=12,
        ),
        padding=16,
        on_click=on_click,
        ink=on_click is not None,                                     # ripple effect only when tappable
    )