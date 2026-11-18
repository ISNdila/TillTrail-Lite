# views/__init__.py
# Package marker. Re-exports the six screens so main.py can write
# `from views import HomeView, ...`. (Absolute imports, because main.py lives at the project root.)

from views.add_entry_view import AddEntryView
from views.history_view import HistoryView
from views.home_view import HomeView
from views.recovery_view import RecoveryView
from views.setup_view import SetupView
from views.summary_view import SummaryView

__all__ = [
    "AddEntryView", "HistoryView", "HomeView",
    "RecoveryView", "SetupView", "SummaryView",
]