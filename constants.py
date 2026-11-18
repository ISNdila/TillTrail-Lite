# constants.py
# ---------------------------------------------------------------------------
# Fixed vocabulary of the app (business types, categories, transaction kinds)
# and the one money-formatting helper. Nothing in this file touches the UI or
# the disk, so it can be imported from anywhere without side effects.
# ---------------------------------------------------------------------------

from enum import Enum  # Enum gives us a fixed, typo-proof list of allowed values


class BusinessTypes(Enum):
    """The kinds of business an owner can pick during setup (FR: Setup screen)."""
    SPAZA_SHOP = "Spaza shop"    # member name = code constant, value = text shown to the user
    HAIR_SALON = "Hair salon"
    CATERER = "Caterer"
    MARKET_STALL = "Market stall"
    SERVICES = "Services"
    OTHER = "Other"


class SalesKind(Enum):
    """Categories a SALE can be filed under."""
    AIRTIME = "Airtime"
    GROCERIES = "Groceries"
    COOKED_FOOD = "Cooked food"
    SERVICES = "Services"
    OTHER = "Other"


class ExpenseKind(Enum):
    """Categories an EXPENSE (cost) can be filed under."""
    STOCK = "Stock"
    TRANSPORT = "Transport"
    RENT = "Rent"
    AIRTIME_DATA = "Airtime/Data"
    WAGES = "Wages"
    OTHER = "Other"


class TransactionKind(Enum):
    """The two kinds of ledger entry. The .value is what is saved in the JSON file."""
    SALE = "Sale"
    EXPENSE = "Expense"


def values_of(enum_cls) -> list[str]:
    """Return the display strings of an Enum class, e.g. values_of(SalesKind) -> ['Airtime', ...].

    The views and the models store plain strings (not Enum members), so every
    place that needs a list of choices goes through this one helper.
    """
    return [member.value for member in enum_cls]  # loop over members, keep only the text


def money(cents: int, signed: bool = False) -> str:
    """Format an integer number of cents as South African Rand text.

    Money is stored as whole cents everywhere (never floats) so that
    additions are exact. Examples:
        money(12345678)            -> 'R 123 456.78'
        money(-3000)               -> '-R 30.00'
        money(3000, signed=True)   -> '+R 30.00'
    """
    sign = ""                      # default: no sign character
    if cents < 0:                  # negative amounts always get a minus
        sign = "-"
    elif signed and cents > 0:     # positives only get '+' when the caller asks for it
        sign = "+"
    c = abs(int(cents))            # work with the magnitude so the sign is added only once
    # c // 100 = whole rand (with thousands separators), c % 100 = the 2-digit cents part.
    # The format spec ',' inserts commas, which we then swap for spaces (SA style).
    return f"{sign}R {c // 100:,}.{c % 100:02d}".replace(",", " ")