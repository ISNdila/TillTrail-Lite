# theme.py
# ---------------------------------------------------------------------------
# Single source of truth for colours, spacing and icons so every screen looks
# consistent (NFR-06). Changing a value here restyles the whole app.
# ---------------------------------------------------------------------------

import os

import flet as ft

# ---- Colours (hex strings; every one MUST start with '#') -------------------
BRAND, BRAND_DARK, BRAND_DEEP = "#0B7A67", "#086556", "#053B33"      # main green, darker, deepest
BRAND_500, BRAND_LIGHT, BRAND_TINT = "#14937D", "#D3EEE5", "#EAF6F2"  # mid green, light, very light tint
COST, COST_DARK, COST_LIGHT, COST_TINT = "#C2410C", "#9A3412", "#FADFD2", "#FDF0EA"  # orange family = money out
GOLD, GOLD_TINT, GOLD_INK = "#E9A23B", "#FEF6E7", "#6B4E16"          # readiness / warnings
INK, MUTED, LINE, PAPER, WHITE = "#14201C", "#5B6B66", "#E3E8E5", "#F5F7F4", "#FFFFFF"  # text, grey text, borders, page, white

# ---- Spacing -----------------------------------------------------------------
PAD = 20      # left/right screen padding
RADIUS = 16   # corner radius for cards, fields, buttons
TAP = 56      # minimum tap-target height in px (NFR-03 requires at least 48)

# ---- Icons (keyed by the DISPLAY value, which is what the models store) -------
TYPE_ICONS = {
    "Spaza shop": ft.Icons.STOREFRONT,
    "Hair salon": ft.Icons.CONTENT_CUT,
    "Caterer": ft.Icons.RESTAURANT,
    "Market stall": ft.Icons.SHOPPING_BASKET,
    "Services": ft.Icons.HANDYMAN,
    "Other": ft.Icons.MORE_HORIZ,
}

CATEGORY_ICONS = {
    "Airtime": ft.Icons.SIM_CARD,
    "Groceries": ft.Icons.SHOPPING_BASKET,
    "Cooked food": ft.Icons.RESTAURANT,
    "Services": ft.Icons.VOLUNTEER_ACTIVISM,
    "Stock": ft.Icons.INVENTORY_2,
    "Transport": ft.Icons.LOCAL_TAXI,
    "Rent": ft.Icons.HOME_WORK,
    "Airtime/Data": ft.Icons.WIFI,
    "Wages": ft.Icons.GROUPS,
    "Other": ft.Icons.MORE_HORIZ,
}


def apply_theme(page: ft.Page) -> None:
    """Configure the page once at start-up (NFR-06)."""
    font_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts", "Inter.ttf")
    family = None
    if os.path.exists(font_file):                      # only use the custom font if the file really ships with the app
        page.fonts = {"Inter": "fonts/Inter.ttf"}      # path is relative to the assets folder
        family = "Inter"
    page.theme = ft.Theme(color_scheme_seed=BRAND, font_family=family)  # Material colour scheme derived from our green
    page.theme_mode = ft.ThemeMode.LIGHT               # light only (keeps contrast predictable)
    page.bgcolor = PAPER                               # soft off-white page background
    page.padding = 0                                   # screens manage their own padding