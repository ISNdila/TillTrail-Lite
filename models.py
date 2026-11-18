
# ---------------------------------------------------------------------------
# The two domain entities: Business (who is trading) and Transaction (what
# happened, as a Sale or an Expense). They know how to turn themselves into
# plain dicts for JSON storage and back again. No UI, no file access here.
# ---------------------------------------------------------------------------

from __future__ import annotations  # lets annotations mention classes defined later in the file

import uuid                                   # for short unique entry ids
from abc import ABC, abstractmethod           # Transaction is an abstract base class
from dataclasses import dataclass, asdict     # dataclass = less boilerplate; asdict = object -> dict
from datetime import date                     # used to verify stored dates are real dates

from constants import TransactionKind         # the 'Sale' / 'Expense' strings


@dataclass
class Business:
    """The single business this app tracks (one per phone)."""
    owner_name: str        # shown in the greeting and on the proof summary
    business_name: str
    business_type: str     # one of BusinessTypes values, e.g. 'Spaza shop'
    start_date: str        # ISO date the owner says they started trading

    def to_dict(self) -> dict:
        """Plain dict for JSON. @dataclass already gives us the field list."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> Business:
        """Rebuild a Business from saved JSON. A missing key raises KeyError (handled by the manager)."""
        return cls(
            str(data["owner_name"]),
            str(data["business_name"]),
            str(data["business_type"]),
            str(data["start_date"]),
        )


class Transaction(ABC):
    """Base class for one ledger entry. Subclasses (Sale, Expense) decide sign and kind.

    Entries are NEVER deleted. A mistake is 'voided': it stays in history, is
    marked voided with a reason, and is left out of every total.
    """

    def __init__(self, amount_cents: int, category: str, occurred_on: str,
                 note: str = "", tx_id: str | None = None,
                 voided: bool = False, void_reason: str = ""):
        # Argument order matches how the views and tests construct entries: Sale(cents, category, iso_date, note=...).
        self.id = tx_id or uuid.uuid4().hex[:12]     # FSSB field name is 'id'; new entries get a fresh 12-char id
        self.amount_cents = amount_cents             # always a positive integer number of cents
        self.category = category                     # e.g. 'Airtime' or 'Stock'
        self.occurred_on = occurred_on               # ISO date string 'YYYY-MM-DD'
        self.note = note                             # optional free text (max 80 chars in the UI)
        self.voided = voided                         # True once the entry has been voided
        self.void_reason = void_reason               # why it was voided ('' while live)

    @abstractmethod
    def kind(self) -> str:
        """Return 'Sale' or 'Expense'."""

    @abstractmethod
    def signed_amount(self) -> int:
        """Return the amount with its effect on profit: + for sales, - for costs."""

    def void(self, reason: str) -> None:
        """Mark this entry as voided. Raises ValueError if it already is."""
        if self.voided:
            raise ValueError("Entry is already voided.")
        self.voided, self.void_reason = True, reason  # tuple-assign both fields at once

    def to_dict(self) -> dict:
        """Plain dict for JSON storage."""
        return {
            "id": self.id,
            "kind": self.kind(),                 # stored so from_dict knows which subclass to build
            "amount_cents": self.amount_cents,
            "category": self.category,
            "note": self.note,
            "occurred_on": self.occurred_on,
            "voided": self.voided,
            "void_reason": self.void_reason,
        }

    @staticmethod
    def from_dict(data: dict) -> Transaction:
        """Rebuild the right subclass from saved JSON.

        Raises KeyError / TypeError / ValueError on any bad or tampered data;
        TransactionManager.load() converts those into DataFileError (UC-09).
        """
        cls = _KIND_TO_CLASS[data["kind"]]          # KeyError if the kind is unknown
        amount = data["amount_cents"]
        if isinstance(amount, bool) or not isinstance(amount, int):  # bool is an int subclass, so exclude it
            raise TypeError("amount_cents must be an integer")
        date.fromisoformat(data["occurred_on"])      # ValueError if the stored date is not a real date
        if amount <= 0:                              # FSSB 7.1: amount_cents must be greater than 0
            raise ValueError("amount_cents must be greater than 0")
        if data.get("voided") and not str(data.get("void_reason", "")).strip():
            raise ValueError("a voided entry must have a void_reason")   # FSSB 7.1: reason required when voided
        return cls(
            amount,
            str(data["category"]),
            data["occurred_on"],
            str(data.get("note", "")),               # older/hand-made files may lack optional fields
            data["id"],
            bool(data.get("voided", False)),
            str(data.get("void_reason", "")),
        )


class Expense(Transaction):
    """Money going OUT of the business (stock, transport, rent, ...)."""

    def kind(self) -> str:
        return TransactionKind.EXPENSE.value     # 'Expense'

    def signed_amount(self) -> int:
        return -self.amount_cents                # costs reduce profit, so they are negative


class Sale(Transaction):
    """Money coming IN to the business."""

    def kind(self) -> str:
        return TransactionKind.SALE.value        # 'Sale'

    def signed_amount(self) -> int:
        return self.amount_cents                 # sales increase profit, so they are positive


# Lookup used by Transaction.from_dict. Defined AFTER the subclasses exist.
_KIND_TO_CLASS: dict[str, type[Transaction]] = {
    TransactionKind.SALE.value: Sale,
    TransactionKind.EXPENSE.value: Expense,
}