# validator.py
# ---------------------------------------------------------------------------
# All user-input checking lives here, in one place, with no UI code. Every
# method either returns a CLEAN value or raises ValidationError with a message
# that is safe to show directly to the user.
# ---------------------------------------------------------------------------

from datetime import date                      # for date parsing and "not in the future" check
from decimal import Decimal, InvalidOperation  # exact decimal maths (floats would give 0.1+0.2 errors)


class ValidationError(ValueError):
    """Raised when user input is not acceptable. str(error) is the user-facing message."""


class Validator:
    """Stateless collection of validation helpers (all static, never instantiated)."""

    # Amounts above R100 000 trigger an "Is this correct?" dialog (guards against a mistyped extra zero).
    CONFIRM_ABOVE_CENTS = 100_000 * 100
    # Hard upper limit (R10 million) so absurd values and Decimal overflow are rejected early.
    MAX_AMOUNT_CENTS = 10_000_000 * 100

    @staticmethod
    def parse_amount(text: str) -> int:
        """Turn text such as '45.50', 'R 1 200' or '45,5' into integer cents.

        Raises ValidationError for empty, non-numeric, zero/negative,
        too-large, or more-than-2-decimal input.
        """
        # Strip whitespace, normal spaces and non-breaking spaces ("R 1 200" -> "R1200").
        t = (text or "").strip().replace(" ", "").replace("\u00a0", "")
        if t[:1] in ("R", "r"):    # allow the user to type the currency symbol
            t = t[1:]
        t = t.replace(",", ".")    # accept a decimal comma (common in South Africa)
        if not t:                  # nothing left -> nothing entered
            raise ValidationError("Enter an amount.")
        try:
            value = Decimal(t)     # may raise InvalidOperation for text like 'abc'
            if not value.is_finite():          # reject 'NaN' / 'Infinity' which Decimal accepts
                raise InvalidOperation
        except InvalidOperation:
            raise ValidationError("Use numbers only, for example 45.50.") from None
        if value <= 0:             # zero and negative amounts make no sense for a sale/cost
            raise ValidationError("The amount must be more than R0.")
        if value * 100 > Validator.MAX_AMOUNT_CENTS:   # checked BEFORE quantize to avoid overflow errors
            raise ValidationError("That amount is too large. Check it and try again.")
        if value != value.quantize(Decimal("0.01")):   # more than 2 decimals, e.g. 1.234
            raise ValidationError("Use at most 2 decimals.")
        return int(value * 100)    # exact conversion rand -> cents

    @staticmethod
    def validate_date(text: str, today: date | None = None) -> str:
        """Check an ISO date string ('2026-11-18') is real and not in the future; return it normalised."""
        try:
            d = date.fromisoformat(text)       # raises ValueError for '2026-13-45' etc.
        except (TypeError, ValueError):
            raise ValidationError("Pick a valid date.") from None
        if d > (today or date.today()):        # 'today' parameter makes this testable
            raise ValidationError("The date cannot be in the future.")
        return d.isoformat()

    @staticmethod
    def validate_name(text: str, field: str = "Name") -> str:
        """Required, trimmed, at most 60 characters. 'field' is used in the error message."""
        t = (text or "").strip()
        if not t:
            raise ValidationError(f"{field} is required.")
        if len(t) > 60:
            raise ValidationError(f"{field} must be 60 characters or fewer.")
        return t

    @staticmethod
    def validate_reason(text: str) -> str:
        """Void reason: required, trimmed, at most 120 characters."""
        t = (text or "").strip()
        if not t:
            raise ValidationError("Please add a reason to void.")
        if len(t) > 120:
            raise ValidationError("Keep the reason under 120 characters.")
        return t