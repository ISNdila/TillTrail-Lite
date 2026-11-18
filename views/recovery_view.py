# views/recovery_view.py
# ---------------------------------------------------------------------------
# Shown when the saved data file cannot be read (UC-09). The damaged file is
# copied aside (never deleted or overwritten) and the owner can start again.
# ---------------------------------------------------------------------------

import os
from datetime import datetime

import flet as ft

from theme import (BRAND, BRAND_DARK, BRAND_LIGHT, BRAND_TINT, COST, GOLD, GOLD_TINT, INK, MUTED,
                   PAPER, WHITE)
from views.helpers import BOLD, XB, big_button, card, icon_tile, pill, screen, section, text


class RecoveryView:
    def __init__(self, app, kept: str | None = None):
        self.app = app
        self.kept = kept                          # path of the preserved copy, or None if copying failed

    def _ok(self, _) -> None:
        """Start fresh: clear memory only. The kept copy stays on disk untouched."""
        self.app.manager.reset()
        self.app.navigate("/setup")

    def build(self) -> ft.Control:
        failed = self.kept is None                # True when even the safety copy could not be made
        badge = ft.Stack(
            [ft.Container(width=128, height=128, border_radius=64, bgcolor=GOLD_TINT),
             ft.Container(ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, size=44, color=GOLD), left=16, top=16,
                          width=96, height=96, border_radius=48, bgcolor=WHITE,
                          border=ft.Border.all(1, "#F6E2BC"), alignment=ft.Alignment.CENTER),
             ft.Container(ft.Icon(ft.Icons.SHIELD_OUTLINED, size=20, color=WHITE), right=0, bottom=0,
                          width=40, height=40, border_radius=20, bgcolor=COST if failed else BRAND,
                          border=ft.Border.all(4, PAPER), alignment=ft.Alignment.CENTER)],
            width=128, height=128,
        )
        title = "Could not protect your old data" if failed else "We could not read your saved data"
        line = ("Your file was not changed. Close the app and ask someone to help you."
                if failed else "A copy was kept.")
        hero = ft.Container(
            content=ft.Column(
                [badge, ft.Container(height=12),
                 text(title, 26, XB, text_align=ft.TextAlign.CENTER),
                 text(line, 16, color=MUTED, text_align=ft.TextAlign.CENTER)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
            padding=ft.Padding.only(left=24, right=24, top=56),
        )
        if failed or self.kept is None:           # 'or' branch only narrows the type for the checker
            return screen([hero])                 # stay here, offer no reset: nothing may be overwritten

        kept_card = card(ft.Row([
            icon_tile(ft.Icons.INSERT_DRIVE_FILE_OUTLINED, BRAND, BRAND_TINT, 48),
            ft.Column([text(os.path.basename(self.kept), 15, BOLD, font_family="monospace"),
                       text(f"Saved {datetime.now():%d %b %Y, %H:%M}", 12, color=MUTED)],
                      spacing=2, expand=True),
            pill("Kept", BRAND_DARK, BRAND_LIGHT, ft.Icons.LOCK_OUTLINE)], spacing=14))

        def step(n: int, s: str) -> ft.Row:
            """One numbered 'what happens next' line."""
            return ft.Row([ft.Container(text(str(n), 12, BOLD, color=WHITE), width=28, height=28,
                                        border_radius=14, bgcolor=INK, alignment=ft.Alignment.CENTER),
                           text(s, 14, expand=True)], spacing=12)

        return screen(
            [
                hero,
                section(kept_card,
                        ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE, size=16, color=BRAND),
                                text("Not deleted and not overwritten", 12, color=MUTED)], spacing=6),
                        top=32),
                section(text("What happens next", 14, BOLD),
                        step(1, "Set up your business again. It takes under a minute."),
                        step(2, "New sales and costs start on a clean record."),
                        step(3, "Need your old records? Show the kept copy to someone who can help."),
                        top=28, spacing=12),
            ],
            bottom=ft.Row([big_button("OK, set up again", ft.Icons.ARROW_FORWARD, self._ok)]),
        )