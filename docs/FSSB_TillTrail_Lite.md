# FSSB: TillTrail Lite (final, as built)

| | |
|---|---|
| **Project** | TillTrail Lite: an offline Flet app where informal traders record sales and costs, see their profit, and copy a Proof of Trading summary |
| **Programme** | FNB App Academy, Phase 3 capstone |
| **Criteria** | Social impact (financial inclusion), innovation (a proof-of-trading summary built from cash records); job creation is indirect, through business survival |
| **Stack** | Python 3.10+, Flet 1.1.2 (pinned), JSON file persistence, pytest; no backend, no network code |
| **Version / date** | **1.0 (as built)**, 23 November 2026. Supersedes v0.1 (13 November 2026) |
| **Related files** | `README.md`, `TillTrail_Lite_Capstone_Brief.md` (persona, wireframes, flows), `FSSB_TillTrail.md` (full-product roadmap) |
| **Diagrams** | Mermaid: view on GitHub, in VS Code with a Mermaid extension, or on mermaid.live |

### Evidence legend
| Label | Meaning |
|---|---|
| **Verified** | Checked by running it: the 28 logic tests pass; `pyflakes` reports nothing; Flet 1.1.2 installs and every view module imports |
| **Reported** | Stated in the implementation notes (every screen constructed and its handlers exercised against Flet 1.1.2) and confirmed by the owner (runs with `flet run` and `flet run --web`); not re-run here |
| **Not verified** | Not done: timing on a real phone, and peer or trader tests. The Android APK was not built (see section 2.1) |

---

## 1. Problem statement

Informal township traders who sell for cash keep no usable records, so they cannot tell whether they are making a profit and cannot show their trading history to a funder or adviser.

- **Who:** cash-based micro-traders (spaza shops, salons, caterers, market stalls).
- **Pain:** records live in memory or an exercise book, so profit is a guess and there is nothing to show a funder.
- **Why it matters (programme data):** about 3 million MSMEs; 70 to 80% of small businesses fail within five years, with unprofitability the most common cause; about 15% of MSME owners are financially excluded (Phase 2, Module 2 Topic 4).


## 2. Scope and constraints

### 2.1 Scope (MoSCoW) and delivery status
| Priority | Feature | Status |
|---|---|---|
| **Must** | Business setup (UC-01) | Delivered |
| **Must** | Record a sale (UC-02) and an expense (UC-03) | Delivered |
| **Must** | Dashboard: today, week, month, profit (UC-04) | Delivered |
| **Must** | History and void with reason (UC-05, UC-06) | Delivered |
| **Must** | JSON persistence and recovery from an unreadable file (UC-09) | Delivered |
| **Must** | Consistent theme | Delivered |
| **Descoped** | Android APK | Not built. The submission instructions ask for the project folder; the app runs on a PC (`flet run`) and in a browser (`flet run --web`) |
| **Should** | Readiness score (UC-07) | Delivered |
| **Should** | Proof of Trading summary with copy (UC-08) | Delivered |
| **Could** | Customer credit book | Not built (backlog) |
| **Could** | Formalisation checklist | Not built (backlog) |
| **Won't (this version)** | Funding match, share/consent log, backup/restore screen, admin catalogue, integrity hash, PDF export | Not built (see full-product roadmap) |

Items marked Could and Won't are kept here as the documented backlog. They are **not** part of the delivered scope.

### 2.2 Added during the build (not in v0.1)
- History grouped by day with a day net, filter chips (All, Sales, Costs, Voided) and paging of 100 entries ("Show more").
- Home period tabs (Today, This week, This month), a funding-readiness teaser and the four newest entries.
- An amount ceiling of R10 million and a guard against `NaN` and `Infinity`.
- Validation of the data file on load (positive amounts, unique ids, a reason on every voided entry); a violation starts the recovery flow (UC-09).
- Toast confirmations and errors, a phone-sized window on PC, and a "Saved on phone" badge.

### 2.3 Constraints
Solo developer; offline only; data stays on the device; no backend; JSON persistence as taught in the course; Flet pinned to 1.1.2.

## 3. Assumptions

| ID | Assumption | If false | How tested | Status |
|---|---|---|---|---|
| A1 | A trader will record entries if each takes under 30 seconds | Records are incomplete | Time 5 peer testers | Pending |
| A2 | The target user has an Android phone that can install an APK | Wrong platform | Ask 2 to 3 traders | Pending |
| A3 | A single JSON file on the device is reliable enough for the pilot | Data loss | Save-and-restart, rollback and corrupt-file tests | **Verified** (logic) |
| A4 | Plain English labels are understood; other languages come later | Low adoption | Observe unaided use | Pending |
| A5 | Classmates are an acceptable stand-in for traders in peer tests | Findings miss real-user problems | Test with at least 2 to 3 real traders and record who tested what | Pending |
| A6 | The readiness score weights are reasonable | Score misleads | Labelled "indicative"; review with an adviser | Open (placeholder weights) |
| A7 | A self-recorded summary is useful to a funder as supporting evidence | Core value unproven | Not validated in the capstone; state this in the write-up | Open |
| A8 | The Flet version used builds an APK on the available PC | Cannot deliver an APK | Attempted; the build stopped at a Windows Developer Mode (symlink) requirement and was not pursued | Descoped |
| A9 | About 2 hours a day for the build period | Scope too big | Cut rule applied; Musts and Shoulds delivered | Met |
| A10 | Entries are mostly made the same day | Dates wrong | Date defaults to today; past dates allowed, future dates rejected | Designed for |

## 4. Use case model

### 4.1 Actors
| Actor | Type | Description |
|---|---|---|
| Business Owner | Primary | Records trading, views results, copies the summary |
| Device Storage | Secondary | The local data file (`data.json`) the app reads and writes |

### 4.2 Use case diagram
```mermaid
flowchart LR
  Owner{{Business Owner}}
  Store{{Device Storage}}

  subgraph SYS["TillTrail Lite"]
    UC01(["UC-01 Set up business"])
    UC02(["UC-02 Record a sale"])
    UC03(["UC-03 Record an expense"])
    UC04(["UC-04 View dashboard"])
    UC05(["UC-05 View history"])
    UC06(["UC-06 Void a transaction"])
    UC07(["UC-07 View readiness score"])
    UC08(["UC-08 View proof of trading summary"])
    UC09(["UC-09 Recover from unreadable data file"])
  end

  Owner --- UC01
  Owner --- UC02
  Owner --- UC03
  Owner --- UC04
  Owner --- UC05
  Owner --- UC06
  Owner --- UC07
  Owner --- UC08
  Owner --- UC09
  Store --- UC01
  Store --- UC02
  Store --- UC03
  Store --- UC06
  Store --- UC09

  UC06 -. extend .-> UC05
  UC08 -. include .-> UC07
```

## 5. List of use cases

| ID | Use case | Primary actor | Priority | Screen (route) | Status |
|---|---|---|---|---|---|
| UC-01 | Set up business | Business Owner | Must | SetupView (`/setup`) | Delivered |
| UC-02 | Record a sale | Business Owner | Must | AddEntryView (`/add`) | Delivered |
| UC-03 | Record an expense | Business Owner | Must | AddEntryView (`/add`) | Delivered |
| UC-04 | View dashboard | Business Owner | Must | HomeView (`/home`) | Delivered |
| UC-05 | View history | Business Owner | Must | HistoryView (`/history`) | Delivered |
| UC-06 | Void a transaction | Business Owner | Must | HistoryView (detail sheet and dialog) | Delivered |
| UC-07 | View readiness score | Business Owner | Should | SummaryView (`/proof`), teaser on HomeView | Delivered |
| UC-08 | View proof of trading summary | Business Owner | Should | SummaryView (`/proof`) | Delivered |
| UC-09 | Recover from unreadable data file | Business Owner | Must | RecoveryView (`/recovery`) | Delivered |

## 6. Use case narratives

**UC-01 Set up business**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** No business is stored.
- **Trigger:** First launch, or the data file is missing.
- **Main flow:** (1) System shows the Setup screen. (2) Owner enters owner name and business name, picks a business type, and picks a start date (a date picker that cannot choose a future date). (3) Owner taps Save. (4) System validates the fields. (5) System creates the Business, writes the data file and opens Home.
- **Alternative flows:** 4a A field is empty or too long, or the date is invalid or in the future: system shows a message under the field and does not save. 5a The file cannot be written: system shows an error and the business is not stored.
- **Postconditions:** One Business is stored in the data file.
- **Rules:** BR-01, BR-07.

**UC-02 Record a sale**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps "Sale" on Home.
- **Main flow:** (1) System opens New entry in sale mode, with the amount field focused and the date set to today. (2) Owner types the amount and taps a category chip; the note (up to 80 characters) and date are optional. (3) Owner taps Save sale (or presses Enter). (4) System shows every problem at once, or converts the amount to cents and validates it. (5) System creates a Sale, appends it and saves the file. (6) System returns to Home and shows a toast with the amount.
- **Alternative flows:** 4a Amount is empty, zero, negative, not a number, has more than 2 decimals or exceeds R10 million: message, nothing saved. 4b Amount is above R100 000: dialog "Is R… correct?"; Owner confirms or edits. 4c Date is in the future: message, nothing saved. 4d No category chosen: "Pick a category." 5a The file cannot be written: error toast, the entry stays on screen and the list is unchanged.
- **Postconditions:** A Sale exists; totals include it.
- **Rules:** BR-02, BR-03, BR-04, BR-07, BR-11.

**UC-03 Record an expense**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps "Cost" on Home, or switches the Sale/Cost toggle on the New entry screen.
- **Main flow:** As UC-02 in cost mode, with the expense categories (Stock, Transport, Rent, Airtime/Data, Wages, Other). System creates an Expense.
- **Alternative flows:** Same as UC-02. Switching kind clears the chosen category.
- **Postconditions:** An Expense exists; profit is reduced by its amount.
- **Rules:** BR-02, BR-03, BR-04, BR-07, BR-11.

**UC-04 View dashboard**
- **Actor:** Business Owner. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** The app opens or Owner taps Home.
- **Main flow:** (1) System greets the owner and shows the business name. (2) System shows the profit card for the selected period (Today, This week or This month) with sales and costs, ignoring voided entries; Owner taps a tab to change the period. (3) System shows "Sale" and "Cost" buttons, the funding-readiness teaser and the four newest entries.
- **Alternative flows:** 3a No entries yet: system shows "Record your first sale". Owner taps "See all" for History, or the teaser for the Proof screen.
- **Postconditions:** None.
- **Rules:** BR-05, BR-06.

**UC-05 View history**
- **Actor:** Business Owner. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps History.
- **Main flow:** (1) System lists entries newest first, grouped by day with a day net. (2) Owner may filter by All, Sales, Costs or Voided. (3) Voided entries are shown struck through with a "voided" label. (4) System shows 100 entries at a time with "Show more". (5) Owner taps an entry to open its details.
- **Alternative flows:** 1a No entries: system shows an empty state.
- **Postconditions:** None.
- **Rules:** BR-03, BR-13.

**UC-06 Void a transaction**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** The entry exists and is not voided.
- **Trigger:** Owner opens an entry in History and taps "Void entry".
- **Main flow:** (1) System opens the "Void this entry?" dialog asking for a reason. (2) Owner types a reason (up to 120 characters) and confirms. (3) System marks the entry voided with the reason and saves the file. (4) System refreshes the list and shows "Entry voided. Totals updated."
- **Alternative flows:** 2a Reason is empty: message, the dialog stays open. 2b Owner cancels: nothing changes. 3a The file cannot be written: error toast and the entry is not voided (rolled back). 1a The entry is already voided: the button reads "Already voided" and is disabled.
- **Postconditions:** The entry stays in the file, marked voided; totals exclude it.
- **Rules:** BR-03, BR-05, BR-07, BR-11.

**UC-07 View readiness score**
- **Actor:** Business Owner. **Priority:** Should.
- **Preconditions:** A business exists.
- **Trigger:** Owner opens the Proof tab, or taps the readiness teaser on Home.
- **Main flow:** (1) System counts the days of data and the days with entries in the last 30 days. (2) System calculates the three factors in BR-08. (3) System shows the score (0 to 100), three factor bars with points, one plain tip based on the weakest factor, and the label "indicative only". The Home teaser shows the score in a ring.
- **Alternative flows:** 1a Fewer than 7 days of data: "Keep recording: X more days needed" and no score.
- **Postconditions:** None.
- **Rules:** BR-08.

**UC-08 View proof of trading summary**
- **Actor:** Business Owner. **Priority:** Should.
- **Preconditions:** At least one non-voided entry exists.
- **Trigger:** Owner taps the Proof tab.
- **Main flow:** (1) System builds a summary for the last 30 days: period, sales, expenses, net, days with entries, average sales per trading day. (2) System includes the readiness score (UC-07; 0 until 7 days of data). (3) System shows the statement "Self-recorded and unaudited". (4) Owner taps Copy; the app puts a plain-text version, with business name, type, owner and "Trading since", on the clipboard to paste into a message.
- **Alternative flows:** 1a No non-voided entries: system shows an empty state instead of a summary.
- **Postconditions:** None. The app never sends data anywhere.
- **Rules:** BR-09.

**UC-09 Recover from unreadable data file**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** The app starts and the data file exists but cannot be read, is not valid JSON, has the wrong shape, or breaks a stored-data rule (BR-12).
- **Trigger:** Loading raises `DataFileError`.
- **Main flow:** (1) System catches the error. (2) System copies the damaged file to `data.bad.json` (with a timestamp if one already exists). (3) System shows "We could not read your saved data. A copy was kept." and the kept file name. (4) Owner taps OK. (5) System clears the in-memory data and opens Setup (UC-01).
- **Alternative flows:** 2a The copy fails: system shows "Could not protect your old data", the file is left unchanged, no reset is offered, and the owner is asked to close the app and get help.
- **Postconditions:** The damaged file is preserved; new data starts clean.
- **Rules:** BR-07, BR-10, BR-12.

## 7. Entities

Persisted in one JSON file, `data.json`, shaped `{"version": 1, "business": {...}, "transactions": [...]}`. Money is stored as integer cents. Dates are ISO text (`YYYY-MM-DD`).

### 7.1 Stored entities
| Entity | Attributes (type) | Constraints |
|---|---|---|
| **Business** | owner_name (text), business_name (text), business_type (text), start_date (date) | Exactly one per file; names 1 to 60 characters; start date real and not in the future |
| **Transaction** | id (text), kind (`Sale` or `Expense`), amount_cents (int), category (text), note (text), occurred_on (date), voided (bool), void_reason (text) | `id` unique (12-character hex); amount_cents an integer greater than 0 and at most 1 000 000 000; occurred_on a real date, not in the future; never deleted; void_reason required when voided; note at most 80 characters in the app; void_reason at most 120 |

`kind` is written to the file (with a capital letter: `Sale`, `Expense`) so the right class can be rebuilt on load. In the code it comes from the object's class through `kind()`, not from a field.

### 7.2 Derived objects (calculated, never stored)
| Object | Attributes (type) | Built by |
|---|---|---|
| **PeriodTotals** | sales_cents (int), expenses_cents (int), profit_cents (int), days_with_entries (int) | TransactionManager |
| **ReadinessScore** | score (int), consistency_pts (int), history_pts (int), profitability_pts (int), tip (text) | ReadinessCalculator |
| **ProofSummary** | period_start (date), period_end (date), sales_cents (int), expenses_cents (int), net_cents (int), active_days (int), avg_daily_sales_cents (int), readiness_score (int), statement (text) | SummaryBuilder |

### 7.3 Reference lists (enumerations in `constants.py`)
- `BusinessTypes`: Spaza shop, Hair salon, Caterer, Market stall, Services, Other.
- `SalesKind`: Airtime, Groceries, Cooked food, Services, Other.
- `ExpenseKind`: Stock, Transport, Rent, Airtime/Data, Wages, Other.
- `TransactionKind`: Sale, Expense.

### 7.4 Where the data lives
`data.json` is in the app's storage folder: the path in `FLET_APP_STORAGE_DATA` inside a built phone app, or `~/.tilltrail/` on a PC. A damaged file is copied to `data.bad.json` in the same folder. Neither is committed to the repository.

## 8. Domain class diagram (conceptual)

Concepts and relationships only, with no fields.

```mermaid
classDiagram
  class BusinessOwner
  class Business
  class Transaction
  class Sale
  class Expense
  class Category
  class ReadinessScore
  class ProofSummary

  BusinessOwner "1" --> "1" Business : runs
  Business "1" --> "0..*" Transaction : records
  Transaction <|-- Sale
  Transaction <|-- Expense
  Transaction "0..*" --> "1" Category : classified as
  Business "1" --> "0..1" ReadinessScore : assessed by
  Business "1" --> "0..*" ProofSummary : summarised in
```

`Category` is a concept here and plain text in the code (`SalesKind` or `ExpenseKind`, section 7.3).

## 9. Class diagram (design, as built)

Layers: **Views** (Flet screens) get the shared `AppShell` and use the **TransactionManager** and the calculators; the manager uses a store (`JsonDataStore`) and the `Validator`; **models** and **result objects** carry the data. Views never read the file directly. Private helper methods (names starting with `_`) and the UI helper functions in `views/helpers.py` are omitted. `ReadinessCalculator.compute`, `SummaryBuilder.build` and `Validator`'s methods are class-level methods (class methods or static methods).

Every stored entity in section 7.1 and every derived object in section 7.2 appears below with the same fields.

```mermaid
classDiagram
  direction LR

  class BusinessTypes {
    <<enumeration>>
    SPAZA_SHOP
    HAIR_SALON
    CATERER
    MARKET_STALL
    SERVICES
    OTHER
  }
  class SalesKind {
    <<enumeration>>
    AIRTIME
    GROCERIES
    COOKED_FOOD
    SERVICES
    OTHER
  }
  class ExpenseKind {
    <<enumeration>>
    STOCK
    TRANSPORT
    RENT
    AIRTIME_DATA
    WAGES
    OTHER
  }
  class TransactionKind {
    <<enumeration>>
    SALE
    EXPENSE
  }

  class Business {
    +str owner_name
    +str business_name
    +str business_type
    +str start_date
    +to_dict() dict
    +from_dict(data) Business
  }
  class Transaction {
    <<abstract>>
    +str id
    +int amount_cents
    +str category
    +str note
    +str occurred_on
    +bool voided
    +str void_reason
    +kind() str
    +signed_amount() int
    +void(reason) None
    +to_dict() dict
    +from_dict(data) Transaction
  }
  class Sale {
    +kind() str
    +signed_amount() int
  }
  class Expense {
    +kind() str
    +signed_amount() int
  }

  class PeriodTotals {
    +int sales_cents
    +int expenses_cents
    +int profit_cents
    +int days_with_entries
  }
  class ReadinessScore {
    +int score
    +int consistency_pts
    +int history_pts
    +int profitability_pts
    +str tip
  }
  class ProofSummary {
    +str period_start
    +str period_end
    +int sales_cents
    +int expenses_cents
    +int net_cents
    +int active_days
    +int avg_daily_sales_cents
    +int readiness_score
    +str statement
  }

  class ValidationError
  class DataFileError
  class Validator {
    +int CONFIRM_ABOVE_CENTS
    +int MAX_AMOUNT_CENTS
    +parse_amount(text) int
    +validate_date(text, today) str
    +validate_name(text, field) str
    +validate_reason(text) str
  }
  class StoreLike {
    <<interface>>
    +load() dict
    +save(data) None
  }
  class JsonDataStore {
    +str path
    +load() dict
    +save(data) None
    +preserve_bad_file() str
  }
  class TransactionManager {
    +StoreLike store
    +Business business
    +list transactions
    +load() None
    +save() None
    +reset() None
    +set_business(business) None
    +add(tx) None
    +void(tx_id, reason) None
    +totals(start, end) PeriodTotals
    +recent(limit) list
    +first_entry_date() date
  }
  class ReadinessCalculator {
    +int MIN_DAYS
    +int WINDOW_DAYS
    +int FULL_HISTORY_DAYS
    +days_of_data(manager, today) int
    +compute(manager, today) ReadinessScore
  }
  class SummaryBuilder {
    +str STATEMENT
    +build(manager, today) ProofSummary
    +as_text(summary, business) str
  }

  class AppShell {
    +list TABS
    +dict ROUTES
    +Page page
    +JsonDataStore store
    +TransactionManager manager
    +Clipboard clipboard
    +Container body
    +NavigationBar nav
    +build() Control
    +start() None
    +navigate(route) None
    +toast(message, error) None
  }
  class SetupView {
    +build() Control
    +on_save(e) None
  }
  class HomeView {
    +build() Control
  }
  class AddEntryView {
    +build() Control
    +on_save(e) None
  }
  class HistoryView {
    +build() Control
    +on_void(e) None
  }
  class SummaryView {
    +build() Control
    +on_copy(e) None
  }
  class RecoveryView {
    +build() Control
  }

  Transaction <|-- Sale
  Transaction <|-- Expense
  Sale ..> TransactionKind
  Expense ..> TransactionKind
  TransactionManager "1" o-- "0..*" Transaction
  TransactionManager "1" o-- "0..1" Business

  StoreLike <|.. JsonDataStore
  JsonDataStore ..> DataFileError
  Validator ..> ValidationError
  TransactionManager ..> StoreLike
  TransactionManager ..> Validator
  TransactionManager ..> PeriodTotals
  ReadinessCalculator ..> TransactionManager
  ReadinessCalculator ..> ReadinessScore
  SummaryBuilder ..> TransactionManager
  SummaryBuilder ..> ReadinessCalculator
  SummaryBuilder ..> ProofSummary

  AppShell o-- TransactionManager
  AppShell o-- JsonDataStore
  AppShell --> SetupView
  AppShell --> HomeView
  AppShell --> AddEntryView
  AppShell --> HistoryView
  AppShell --> SummaryView
  AppShell --> RecoveryView

  SetupView ..> TransactionManager
  SetupView ..> Validator
  SetupView ..> BusinessTypes
  HomeView ..> TransactionManager
  HomeView ..> ReadinessCalculator
  AddEntryView ..> TransactionManager
  AddEntryView ..> Validator
  AddEntryView ..> SalesKind
  AddEntryView ..> ExpenseKind
  HistoryView ..> TransactionManager
  HistoryView ..> Validator
  SummaryView ..> SummaryBuilder
  SummaryView ..> ReadinessCalculator
```

### Traceability: use case to code and tests
| Use case | Screen | Classes used | Main tests (`tests/test_logic.py`) |
|---|---|---|---|
| UC-01 | SetupView | TransactionManager, Validator, Business | `test_validate_date_rejects_future_and_garbage` |
| UC-02, UC-03 | AddEntryView | TransactionManager, Validator, Sale, Expense | `test_parse_amount`, `test_add_rejects_bad_entries`, `test_save_failure_rolls_back`, `test_signed_amount_and_kind` |
| UC-04 | HomeView | TransactionManager, PeriodTotals, ReadinessCalculator | `test_period_totals_respect_date_range_inclusive`, `test_voided_entries_excluded` |
| UC-05 | HistoryView | TransactionManager, Transaction | `test_recent_orders_newest_first_and_limit` |
| UC-06 | HistoryView | TransactionManager, Validator | `test_void_twice_and_unknown_id_and_blank_reason`, `test_void_rolls_back_on_save_failure` |
| UC-07 | SummaryView, HomeView | ReadinessCalculator, ReadinessScore | `test_readiness_none_below_seven_days`, `test_readiness_scores_a_full_month`, `test_readiness_zero_profit_points_and_tip`, `test_history_points_cap_at_90_days` |
| UC-08 | SummaryView | SummaryBuilder, ProofSummary | `test_summary_text_has_one_item_per_line`, `test_summary_none_when_everything_voided` |
| UC-09 | AppShell, RecoveryView | JsonDataStore, TransactionManager | `test_bad_file_is_kept`, `test_structurally_wrong_data_raises_datafileerror`, `test_load_rejects_duplicate_ids`, `test_load_rejects_zero_amount_and_voided_without_reason` |
| Persistence | | JsonDataStore | `test_save_and_reload`, `test_failed_save_leaves_no_temp_files`, `test_transaction_round_trip_keeps_subclass` |

## 10. Business rules

| ID | Rule |
|---|---|
| BR-01 | Owner name, business name and business type are required; names are 1 to 60 characters; the start date must be a real date and not in the future. |
| BR-02 | Amounts are entered in rand and stored as integer cents: greater than 0, at most 2 decimal places (a decimal comma is accepted), at most R10 million. Above R100 000 the app asks the user to confirm. |
| BR-03 | Transactions are never deleted. A mistake is voided with a required reason; voided entries stay in the file and in History. |
| BR-04 | An entry's date defaults to today and cannot be in the future. |
| BR-05 | Voided entries are excluded from all totals. A Sale adds to profit and an Expense reduces it. |
| BR-06 | Today is the current date. This week runs from Monday to today. This month runs from the 1st to today. Profit = sales minus expenses. |
| BR-07 | Saving writes to a temporary file, flushes it, and then replaces the data file, so a failed save cannot corrupt existing data. A failed save is rolled back in memory. Every file operation is guarded. |
| BR-08 | **Readiness score (0 to 100, indicative):** consistency up to 50 points (days with entries in the last 30 days divided by 30); history up to 30 points (days since the first entry, capped at 90, divided by 90); profitability 20 points if net profit over the last 30 days is above 0. Shown only with at least 7 days of data. Weights are placeholders, not a credit score. |
| BR-09 | The summary covers the last 30 days and always states "Self-recorded and unaudited". |
| BR-10 | A damaged data file is never overwritten or deleted; it is kept as `data.bad.json` (or `data.bad.<timestamp>.json`) before new data starts. |
| BR-11 | A note is at most 80 characters; a void reason is required and at most 120. |
| BR-12 | On load, stored data must obey section 7.1 (integer amount above 0, real dates, unique ids, a reason on every voided entry). Any violation is treated as an unreadable file (UC-09). |
| BR-13 | History renders 100 entries at a time. |

## 11. Non-functional requirements

| ID | Requirement | Status |
|---|---|---|
| NFR-01 | Works fully offline; no network use and no special permissions. | **Verified** (no network imports in any module) |
| NFR-02 | Opens and shows the dashboard in under 2 seconds with 1 000 transactions on a mid-range phone. | Reported on a PC (load about 4 ms, totals about 1 ms, history paged); **Not verified** on a phone |
| NFR-03 | Tap targets of at least 48 px; numeric keyboard for amounts; icons paired with text. | Reported (56 px buttons, 48 px chips, numeric keyboard) |
| NFR-04 | Runs on a PC and in a browser (an Android APK was planned but descoped). | PC and browser: confirmed by the owner (`flet run`, `flet run --web`); APK not built |
| NFR-05 | Calculation logic has automated tests that pass. | **Verified** (28 passed) |
| NFR-06 | The theme is applied once; colours and spacing are consistent. | Reported (`apply_theme` plus one constants set in `theme.py`) |
| NFR-07 | Personal data stays on the device; the app shares nothing. | **Verified** (no network code); the owner copies the summary text manually |

## 12. Deviations from FSSB v0.1

| v0.1 said | As built | Reason |
|---|---|---|
| UC-08: "More, then Proof of Trading" | A Proof tab in the bottom bar | One fewer tap |
| UC-07: a separate readiness screen | Shown on the Proof screen, with a teaser on Home | Keeps the app to three tabs |
| UC-04: shows today, week and month | Shows one period at a time with tabs | Cleaner phone layout |
| `kind` stored as `sale` or `expense` | Stored as `Sale` or `Expense` | Single lookup keyed by the enumeration value |
| Data file in the repo's `data/` folder, `tilltrail_data.json` | `data.json` in app storage (or `~/.tilltrail/`) | Runtime data must not live in the repository; storage path works on Android |


## 13. Known limitations and future work

1. Optional: build and test an Android APK (`flet build apk`; on Windows it needs Developer Mode switched on) and time the dashboard with 1 000 entries on a real phone (NFR-02, NFR-04).
2. Record peer tests and at least 2 to 3 real-trader tests, including who tested what (G2, G3, A5).
3. Android Back button currently exits the app; route it to Home.
4. Edit business profile (name, type, start date) from a settings screen.
5. Accessibility pass: screen-reader labels and a contrast check of the grey text.
6. UI regression tests for the views (today they are smoke-tested only).
7. Backlog (Could and Won't): credit book, formalisation checklist, funding match, share/consent log, backup and restore screen, admin catalogue, integrity hash, PDF export.
8. The readiness weights and the usefulness of the summary to funders are not validated with an adviser or lender.

## 14. Course requirement check

| Phase 3 requirement | Where it is met | Status |
|---|---|---|
| Problem statement, target user, key features | Sections 1 and 2; the brief's persona | Met |
| User flow or sketch, inclusive design, MoSCoW | The brief; section 2.1 | Met |
| A class modelling a real entity, with inheritance | Business, Transaction, Sale, Expense (section 9) | Met |
| JSON persistence | JsonDataStore (sections 7 and 9) | Met (Verified) |
| try/except and friendly errors | BR-07, BR-12, UC-09, Validator | Met (Verified) |
| Multi-view Flet UI with a theme | Six views and `theme.py` | Met (Reported) |
| Testing and peer feedback | 28 unit tests; peer tests pending | Partly met |
| README | `README.md` | Met |
| APK | Not built; the submission instructions ask for the project folder | Not applicable (descoped) |
