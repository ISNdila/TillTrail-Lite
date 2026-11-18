
# ---------------------------------------------------------------------------
# TransactionManager = the "brain" of the app. It owns the Business and the
# list of Transactions, enforces the business rules, persists after every
# change, and answers questions (totals, recent entries). It knows nothing
# about Flet, so it can be unit-tested without a screen.
# ---------------------------------------------------------------------------

from datetime import date
from typing import Protocol

from constants import TransactionKind
from data_store import DataFileError
from models import Business, Transaction
from results import PeriodTotals
from validator import ValidationError, Validator


class StoreLike(Protocol):
    """Anything with load() and save(). The real JsonDataStore and the test MemoryStore both fit."""

    def load(self) -> dict | None: ...

    def save(self, data: dict) -> None: ...


class TransactionManager:
    """Holds app state and applies the rules."""

    def __init__(self, store: StoreLike):
        self.store = store                                  # where data is persisted
        self.business: Business | None = None               # None until setup is completed
        self.transactions: list[Transaction] = []           # oldest first, in the order they were added

    # ------------------------------------------------------------------ persistence
    def load(self) -> None:
        """Load saved data. Raises DataFileError if the file is unreadable or malformed (UC-09)."""
        data = self.store.load()                            # may itself raise DataFileError
        if data is None:                                    # first run: start empty
            self.reset()
            return
        try:
            business = Business.from_dict(data["business"]) if data.get("business") else None
            txs = [Transaction.from_dict(t) for t in data.get("transactions", [])]
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            raise DataFileError(f"Bad data: {e}") from e    # unify every parse failure into one error type
        if len({t.id for t in txs}) != len(txs):            # FSSB 7.1: id must be unique
            raise DataFileError("Bad data: duplicate transaction ids")
        self.business, self.transactions = business, txs    # only assign once EVERYTHING parsed successfully

    def save(self) -> None:
        """Write the whole state to the store. Raises OSError on failure."""
        self.store.save({
            "version": 1,                                   # lets future versions migrate old files
            "business": self.business.to_dict() if self.business else None,
            "transactions": [t.to_dict() for t in self.transactions],
        })

    def reset(self) -> None:
        """Clear the IN-MEMORY state (does not delete any file)."""
        self.business, self.transactions = None, []

    # ------------------------------------------------------------------ commands (roll back if the save fails)
    def set_business(self, business: Business) -> None:
        """Store the business profile and save. On OSError the old value is restored and the error re-raised."""
        previous, self.business = self.business, business
        try:
            self.save()
        except OSError:
            self.business = previous                        # roll back so memory matches the disk
            raise

    def add(self, tx: Transaction) -> None:
        """Validate and append an entry, then save (rolls back on OSError)."""
        if tx.amount_cents <= 0:
            raise ValidationError("Amount must be more than R0")
        if tx.amount_cents > Validator.MAX_AMOUNT_CENTS:
            raise ValidationError("That amount is too large.")
        if not tx.category:
            raise ValidationError("Pick a category.")
        Validator.validate_date(tx.occurred_on)             # real date, not in the future
        self.transactions.append(tx)
        try:
            self.save()
        except OSError:
            self.transactions.pop()                         # undo the append
            raise

    def void(self, tx_id: str, reason: str) -> None:
        """Void an entry (keep it, exclude it from totals). Saves; rolls back on OSError."""
        reason = Validator.validate_reason(reason)          # raises ValidationError if empty/too long
        tx = next((t for t in self.transactions if t.id == tx_id), None)  # first match or None
        if tx is None:
            raise ValidationError("Entry not found.")
        try:
            tx.void(reason)
        except ValueError as e:                             # already voided -> friendly validation error
            raise ValidationError(str(e)) from e
        try:
            self.save()
        except OSError:
            tx.voided, tx.void_reason = False, ""           # undo the void
            raise

    # ------------------------------------------------------------------ queries
    def _live(self, start: str, end: str) -> list[Transaction]:
        """Non-voided entries whose date is between start and end INCLUSIVE (ISO strings sort correctly)."""
        return [t for t in self.transactions
                if not t.voided and start <= t.occurred_on <= end]

    def totals(self, start: str, end: str) -> PeriodTotals:
        """Sales, expenses, profit and active-day count for a date range."""
        live = self._live(start, end)
        sales = sum(t.amount_cents for t in live if t.kind() == TransactionKind.SALE.value)
        costs = sum(t.amount_cents for t in live if t.kind() == TransactionKind.EXPENSE.value)
        days = len({t.occurred_on for t in live})           # a set removes duplicate dates
        return PeriodTotals(sales, costs, sales - costs, days)

    def recent(self, limit: int | None = None) -> list[Transaction]:
        """Entries newest first (by date, then by the order they were added). 'limit' keeps the first N."""
        ordered = sorted(enumerate(self.transactions),
                         key=lambda p: (p[1].occurred_on, p[0]), reverse=True)
        items = [t for _, t in ordered]                     # drop the index, keep the entry
        return items[:limit] if limit else items

    def first_entry_date(self) -> date | None:
        """Date of the earliest NON-voided entry, or None when there are none."""
        dates = [t.occurred_on for t in self.transactions if not t.voided]
        return date.fromisoformat(min(dates)) if dates else None