
# ---------------------------------------------------------------------------
# Unit tests for the logic layer (no Flet, no screen needed).
# Run from the project folder with:  pytest
# ---------------------------------------------------------------------------

from datetime import date, timedelta

import pytest

from constants import money
from data_store import DataFileError, JsonDataStore
from manager import TransactionManager
from models import Business, Expense, Sale, Transaction
from readiness import ReadinessCalculator
from summary import SummaryBuilder
from validator import ValidationError, Validator

TODAY = date(2026, 11, 18)       # fixed "today" so date-based tests never flake


class MemoryStore:
    """In-memory stand-in for JsonDataStore so tests never touch the disk."""

    def __init__(self):
        self.data = None

    def load(self):
        return self.data

    def save(self, data):
        self.data = data


class FailingStore(MemoryStore):
    """Simulates a full disk: every save raises OSError."""

    def save(self, data):
        raise OSError("disk full")


def iso(days_ago: int) -> str:
    """ISO date string N days before TODAY."""
    return (TODAY - timedelta(days=days_ago)).isoformat()


# ----------------------------------------------------------------- validator / money
def test_parse_amount():
    assert Validator.parse_amount("45.50") == 4550
    assert Validator.parse_amount("R 1 200") == 120000
    assert Validator.parse_amount("45,5") == 4550            # decimal comma accepted
    for bad in ["", "0", "-5", "abc", "1.234", "NaN", "1e500", "99999999999"]:
        with pytest.raises(ValidationError):
            Validator.parse_amount(bad)


def test_validate_date_rejects_future_and_garbage():
    assert Validator.validate_date("2026-11-18", today=TODAY) == "2026-11-18"
    with pytest.raises(ValidationError):
        Validator.validate_date("2026-11-19", today=TODAY)
    with pytest.raises(ValidationError):
        Validator.validate_date("not-a-date", today=TODAY)


def test_money_format():
    assert money(12345678) == "R 123 456.78"
    assert money(-3000) == "-R 30.00"
    assert money(3000, signed=True) == "+R 30.00"
    assert money(5) == "R 0.05"


# ----------------------------------------------------------------- models
def test_signed_amount_and_kind():
    assert Sale(1000, "Airtime", iso(0)).signed_amount() == 1000
    assert Expense(1000, "Stock", iso(0)).signed_amount() == -1000
    assert Sale(1, "Other", iso(0)).kind() == "Sale"
    assert Expense(1, "Other", iso(0)).kind() == "Expense"


def test_transaction_round_trip_keeps_subclass():
    original = Expense(2500, "Stock", iso(1), note="bread", tx_id="abc")
    again = Transaction.from_dict(original.to_dict())
    assert isinstance(again, Expense) and again.id == "abc" and again.note == "bread"


@pytest.mark.parametrize("bad", [
    {"kind": "refund", "id": "1", "amount_cents": 1, "category": "x", "occurred_on": "2026-01-01"},
    {"kind": "Sale", "id": "1", "amount_cents": "12", "category": "x", "occurred_on": "2026-01-01"},
    {"kind": "Sale", "id": "1", "amount_cents": 1, "category": "x", "occurred_on": "2026-99-99"},
    {"kind": "Sale"},
])
def test_bad_transaction_data_is_rejected(bad):
    with pytest.raises((KeyError, TypeError, ValueError)):
        Transaction.from_dict(bad)


# ----------------------------------------------------------------- manager
def test_voided_entries_excluded():
    m = TransactionManager(MemoryStore())
    m.add(Sale(10000, "Groceries", iso(0)))
    cost = Expense(3000, "Stock", iso(0))
    m.add(cost)
    m.void(cost.id, "Typed wrong")
    t = m.totals(iso(0), iso(0))
    assert (t.sales_cents, t.expenses_cents, t.profit_cents) == (10000, 0, 10000)


def test_void_twice_and_unknown_id_and_blank_reason():
    m = TransactionManager(MemoryStore())
    s = Sale(100, "Other", iso(0))
    m.add(s)
    with pytest.raises(ValidationError):
        m.void(s.id, "   ")                    # blank reason
    with pytest.raises(ValidationError):
        m.void("nope", "reason")                  # unknown id
    m.void(s.id, "mistake")
    with pytest.raises(ValidationError):
        m.void(s.id, "again")                  # already voided


def test_add_rejects_bad_entries():
    m = TransactionManager(MemoryStore())
    with pytest.raises(ValidationError):
        m.add(Sale(0, "Other", iso(0)))
    with pytest.raises(ValidationError):
        m.add(Sale(100, "Other", (date.today() + timedelta(days=1)).isoformat()))   # future date
    assert m.transactions == []


def test_save_failure_rolls_back():
    m = TransactionManager(FailingStore())
    with pytest.raises(OSError):
        m.add(Sale(100, "Other", iso(0)))
    assert m.transactions == []                   # append was undone
    with pytest.raises(OSError):
        m.set_business(Business("A", "B", "Other", iso(0)))
    assert m.business is None                     # business restored


def test_void_rolls_back_on_save_failure():
    store = MemoryStore()
    m = TransactionManager(store)
    s = Sale(100, "Other", iso(0))
    m.add(s)
    m.store = FailingStore()                      # disk "breaks" before the void
    with pytest.raises(OSError):
        m.void(s.id, "mistake")
    assert s.voided is False and s.void_reason == ""


def test_recent_orders_newest_first_and_limit():
    m = TransactionManager(MemoryStore())
    a, b, c = Sale(100, "Other", iso(2)), Sale(200, "Other", iso(0)), Sale(300, "Other", iso(0))
    for t in (a, b, c):
        m.add(t)
    assert [t.amount_cents for t in m.recent()] == [300, 200, 100]   # same day: later-added first
    assert len(m.recent(2)) == 2


def test_save_and_reload(tmp_path):
    path = str(tmp_path / "data.json")
    m = TransactionManager(JsonDataStore(path))
    m.set_business(Business("Thandi M", "Thandi's Spaza", "Spaza shop", iso(10)))
    m.add(Sale(4550, "Airtime", iso(0)))
    again = TransactionManager(JsonDataStore(path))
    again.load()
    assert again.transactions[0].amount_cents == 4550
    assert again.business is not None and again.business.business_name == "Thandi's Spaza"


def test_bad_file_is_kept(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{oops")
    store = JsonDataStore(str(path))
    with pytest.raises(DataFileError):
        TransactionManager(store).load()
    kept = store.preserve_bad_file()
    assert (tmp_path / "data.bad.json").exists() and kept.endswith("data.bad.json")
    store.preserve_bad_file()                     # second copy must NOT overwrite the first
    assert len(list(tmp_path.glob("data.bad*.json"))) == 2


def test_structurally_wrong_data_raises_datafileerror():
    store = MemoryStore()
    store.data = {"business": None, "transactions": [{"kind": "Sale"}]}   # entry is missing fields
    with pytest.raises(DataFileError):
        TransactionManager(store).load()


def test_failed_save_leaves_no_temp_files(tmp_path):
    store = JsonDataStore(str(tmp_path / "data.json"))
    with pytest.raises(TypeError):
        store.save({"bad": object()})             # not JSON serialisable
    assert list(tmp_path.glob("*.tmp")) == []


# ----------------------------------------------------------------- readiness & summary
def _manager_with_days(days: list[int], sale=1000, cost=0) -> TransactionManager:
    m = TransactionManager(MemoryStore())
    for d in days:
        m.add(Sale(sale, "Other", iso(d)))
        if cost:
            m.add(Expense(cost, "Stock", iso(d)))
    return m


def test_readiness_none_below_seven_days():
    m = _manager_with_days([0, 1, 2])
    assert ReadinessCalculator.compute(m, TODAY) is None


def test_readiness_scores_a_full_month():
    m = _manager_with_days(list(range(30)))       # entries every day for 30 days
    r = ReadinessCalculator.compute(m, TODAY)
    assert r is not None
    assert r.consistency_pts == 50                # 30/30 days
    assert r.history_pts == round(30 * 29 / 90)   # 29 days since first entry
    assert r.profitability_pts == 20              # profit > 0
    assert r.score == r.consistency_pts + r.history_pts + r.profitability_pts


def test_readiness_zero_profit_points_and_tip():
    m = _manager_with_days(list(range(10)), sale=1000, cost=2000)
    r = ReadinessCalculator.compute(m, TODAY)
    assert r is not None and r.profitability_pts == 0


def test_summary_text_has_one_item_per_line():
    m = _manager_with_days(list(range(8)))
    s = SummaryBuilder.build(m, TODAY)
    assert s is not None and s.active_days == 8 and s.avg_daily_sales_cents == 1000
    text = SummaryBuilder.as_text(s, Business("A B", "Shop", "Spaza shop", iso(8)))
    assert len(text.splitlines()) >= 9 and "Self-recorded and unaudited" in text


def test_summary_none_when_everything_voided():
    m = TransactionManager(MemoryStore())
    s = Sale(100, "Other", iso(0))
    m.add(s)
    m.void(s.id, "oops")
    assert SummaryBuilder.build(m, TODAY) is None


# ----------------------------------------------------------------- FSSB 7.1 entity constraints on load
def _tx(**over):
    base = {"kind": "Sale", "id": "1", "amount_cents": 100, "category": "Other",
            "occurred_on": "2026-01-01", "note": "", "voided": False, "void_reason": ""}
    base.update(over)
    return base


def test_load_rejects_zero_amount_and_voided_without_reason():
    for bad in (_tx(amount_cents=0), _tx(voided=True, void_reason="")):
        store = MemoryStore()
        store.data = {"business": None, "transactions": [bad]}
        with pytest.raises(DataFileError):
            TransactionManager(store).load()


def test_load_rejects_duplicate_ids():
    store = MemoryStore()
    store.data = {"business": None, "transactions": [_tx(), _tx()]}
    with pytest.raises(DataFileError):
        TransactionManager(store).load()


# ----------------------------------------------------------------- BR-06 week/month boundaries and BR-08 caps
def test_period_totals_respect_date_range_inclusive():
    m = TransactionManager(MemoryStore())
    for d in (0, 1, 2):
        m.add(Sale(100, "Other", iso(d)))
    assert m.totals(iso(1), iso(0)).sales_cents == 200        # both ends included, day 2 excluded


def test_history_points_cap_at_90_days():
    m = TransactionManager(MemoryStore())
    m.add(Sale(100, "Other", iso(200)))                       # first entry 200 days ago
    for d in range(7):
        m.add(Sale(100, "Other", iso(d)))
    r = ReadinessCalculator.compute(m, TODAY)
    assert r is not None and r.history_pts == 30              # capped at full marks