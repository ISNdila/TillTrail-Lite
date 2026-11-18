
# ---------------------------------------------------------------------------
# Entry point. Creates the page, applies the theme, builds the AppShell
# (navigation + routing + toasts) and decides the first screen:
#   unreadable data file -> /recovery,  no business yet -> /setup,  else -> /home.
# ---------------------------------------------------------------------------

import os

import flet as ft

from data_store import DataFileError, JsonDataStore
from manager import TransactionManager
from theme import BRAND_LIGHT, INK, WHITE, apply_theme
from views import (AddEntryView, HistoryView, HomeView,
                   RecoveryView, SetupView, SummaryView)


def data_path() -> str:
    """Full path of data.json.

    Flet sets FLET_APP_STORAGE_DATA inside a built mobile app; on a PC we fall
    back to ~/.tilltrail.
    """
    base = os.getenv("FLET_APP_STORAGE_DATA") or os.path.join(os.path.expanduser("~"), ".tilltrail")
    try:
        os.makedirs(base, exist_ok=True)           # BR-07: file operations are guarded
    except OSError:
        base = os.getcwd()                         # last resort so the app still starts; later saves report errors
    return os.path.join(base, "data.json")


class AppShell:
    """Owns the page-level pieces shared by all screens."""

    TABS = ["/home", "/history", "/proof"]         # routes that show the bottom navigation bar (order = tab order)
    ROUTES = {                                     # route name -> screen class
        "/setup": SetupView,
        "/home": HomeView,
        "/add": AddEntryView,
        "/history": HistoryView,
        "/proof": SummaryView,
        "/recovery": RecoveryView,
    }

    def __init__(self, page: ft.Page):
        self.page = page
        self.store = JsonDataStore(data_path())                    # the only object that touches the disk
        self.manager = TransactionManager(self.store)          # business rules + in-memory state
        # Clipboard is a Flet 1.x "service". Keep a reference, otherwise it is garbage-collected and unregistered.
        self.clipboard = ft.Clipboard()
        self.body = ft.Container(expand=True)                  # area whose content is swapped on navigation
        self.nav = ft.NavigationBar(
            bgcolor=WHITE, indicator_color=BRAND_LIGHT, height=76,
            on_change=lambda e: self.navigate(self.TABS[e.control.selected_index]),
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME, label="Home"),
                ft.NavigationBarDestination(icon=ft.Icons.HISTORY, label="History"),
                ft.NavigationBarDestination(icon=ft.Icons.RECEIPT_LONG_OUTLINED,
                                            selected_icon=ft.Icons.RECEIPT_LONG, label="Proof"),
            ],
        )

    def build(self) -> ft.Control:
        """SafeArea keeps content clear of notches and system bars."""
        return ft.SafeArea(self.body, expand=True)

    def start(self) -> None:
        """Add the shell to the page, load data, and choose the first screen."""
        self.page.add(self.build())
        try:
            self.manager.load()
        except DataFileError:                                  # UC-09: damaged file
            try:
                kept = self.store.preserve_bad_file()          # keep a copy before anything can overwrite it
            except OSError:
                kept = None                                    # even the copy failed: RecoveryView explains
            self.navigate("/recovery", kept=kept)
            return
        self.navigate("/home" if self.manager.business else "/setup")

    def navigate(self, route: str, **kwargs) -> None:
        """Swap the visible screen. kwargs go to the screen's constructor (e.g. kind='Sale')."""
        view = self.ROUTES[route](self, **kwargs)              # create a fresh screen object
        self.body.content = view.build()                       # build its controls into the body
        if route in self.TABS:                                 # tab screens show the bottom bar
            self.nav.selected_index = self.TABS.index(route)
            self.page.navigation_bar = self.nav
        else:                                                  # setup / add / recovery are full-screen flows
            self.page.navigation_bar = None
        self.page.update()

    def toast(self, message: str, error: bool = False) -> None:
        """Floating message at the bottom. Flet 1.x: page.show_dialog() replaces page.open()."""
        self.page.show_dialog(ft.SnackBar(
            content=ft.Row([ft.Icon(ft.Icons.ERROR_OUTLINE if error else ft.Icons.CHECK_CIRCLE,
                                    color="#FCA98A" if error else "#5FD3B5"),
                            ft.Text(message, color=WHITE, expand=True)], spacing=12),
            bgcolor=INK, behavior=ft.SnackBarBehavior.FLOATING,
            shape=ft.RoundedRectangleBorder(radius=16),
            action=ft.SnackBarAction(label="OK", text_color="#5FD3B5"),   # (SnackBar has no action_color in Flet 1.x)
        ))


def main(page: ft.Page) -> None:
    """Called by Flet once the page exists."""
    page.title = "TillTrail Lite"
    apply_theme(page)
    page.window.width, page.window.height = 400, 820            # phone-sized window when run on a PC
    AppShell(page).start()


ft.run(main, assets_dir="assets")