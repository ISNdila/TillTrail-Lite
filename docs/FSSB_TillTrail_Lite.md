# FSSB: TillTrail Lite

| | |
|---|---|
| **Project** | TillTrail Lite: an offline Flet app where informal traders record sales and expenses and see their profit |
| **Programme** | FNB App Academy, Phase 3 capstone |
| **Criteria** | Social impact (financial inclusion), innovation (proof-of-trading summary from cash records); job creation is indirect, through business survival |
| **Stack** | Python, Flet (pin the course version), JSON file persistence, no backend |
| **Version / date** | 0.1, 13 November 2026 |
| **Scope** | Must and Should items from the capstone brief. The full product is in `FSSB_TillTrail.md` (v1.0 roadmap) |
| **Related files** | `TillTrail_Lite_Capstone_Brief.md` (persona, wireframes, flows, 18-day plan) |
| **Diagrams** | Mermaid: view on GitHub, in VS Code with a Mermaid extension, or on mermaid.live |

---

## 1. Problem statement

Informal township traders who sell for cash keep no usable records, so they cannot tell whether they are making a profit and cannot show their trading history to a funder or adviser.

- **Who:** cash-based micro-traders (spaza shops, salons, caterers, market stalls).
- **Pain:** records live in memory or an exercise book, so profit is a guess and there is nothing to show a funder.
- **Why it matters (programme data):** about 3 million MSMEs; 70 to 80% of small businesses fail within five years, with unprofitability the most common cause; about 15% of MSME owners are financially excluded (Phase 2, Module 2 Topic 4).

### Capstone success measures (testable)
| ID | Measure | Target |
|---|---|---|
| G1 | A first-time tester records a sale without help | under 60 seconds |
| G2 | Peer testers who complete all five test tasks unaided | 4 of 5 |
| G3 | Crashes during two peer tests | 0 |
| G4 | Data still present after closing and reopening the app | always |
| G5 | APK installs and runs on a real Android phone | yes |

## 2. Scope and constraints

| Priority | Features |
|---|---|
| **Must** | Business setup; record a sale; record an expense; dashboard (today, week, month, profit); history list; void with reason; JSON persistence; recovery from an unreadable data file; theme; APK |
| **Should** | Readiness score (3 factors); Proof of Trading summary |
| **Could** | Customer credit book; formalisation checklist |
| **Won't (this version)** | Funding match, share/consent log, backup/restore screen, admin catalogue, integrity hash, PDF export |

**Constraints:** 18 days, solo; offline only; data stays on the device; no backend; JSON persistence as taught in the course.

## 3. Assumptions

| ID | Assumption | If false | How to test |
|---|---|---|---|
| A1 | A trader will record entries if each takes under 30 seconds | Records are incomplete | Time 5 peer testers; note the steps that slow them |
| A2 | The target user has an Android phone that can install an APK | Wrong platform | Ask 2 to 3 traders if you can reach them |
| A3 | A single JSON file on the device is reliable enough for the pilot | Data loss | Save-and-restart tests; corrupted-file test |
| A4 | Plain English labels are understood; other languages come later | Low adoption | Observe unaided use; ask what each label means |
| A5 | Classmates are an acceptable stand-in for traders in peer tests | Findings miss real-user problems | Test with at least 2 to 3 real traders if possible and say clearly which tests used whom |
| A6 | The readiness score weights are reasonable | Score misleads | Label it "indicative"; weights are placeholders to review with an adviser |
| A7 | A self-recorded summary is useful to a funder as supporting evidence | Core value unproven | Not validated in the capstone; state this in the write-up |
| A8 | The Flet version used in the course builds an APK on the available PC | Cannot deliver an APK | Build an empty APK on Day 1 |
| A9 | I can work about 2 hours a day for 18 days | Scope too big | Apply the cut rule: drop the Should items if the Musts are not finished by Day 9 |
| A10 | Entries are mostly made on the same day they happen | Dates wrong | Default the date to today; allow past dates, not future |

## 4. Use case model

### 4.1 Actors
| Actor | Type | Description |
|---|---|---|
| Business Owner | Primary | Records trading, views results |
| Device Storage | Secondary | The local data file the app reads and writes |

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

| ID | Use case | Primary actor | Priority |
|---|---|---|---|
| UC-01 | Set up business | Business Owner | Must |
| UC-02 | Record a sale | Business Owner | Must |
| UC-03 | Record an expense | Business Owner | Must |
| UC-04 | View dashboard | Business Owner | Must |
| UC-05 | View history | Business Owner | Must |
| UC-06 | Void a transaction | Business Owner | Must |
| UC-07 | View readiness score | Business Owner | Should |
| UC-08 | View proof of trading summary | Business Owner | Should |
| UC-09 | Recover from unreadable data file | Business Owner | Must |

## 6. Use case narratives

**UC-01 Set up business**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** No business is stored.
- **Trigger:** First launch, or the data file is missing.
- **Main flow:** (1) System shows the Setup screen. (2) Owner enters owner name, business name, chooses a business type, and a start date (defaults to today). (3) Owner taps Save. (4) System validates the fields. (5) System creates the Business, writes the data file and opens Home.
- **Alternative flows:** 4a A field is empty, too long or the date is in the future: system shows a message under the field and does not save.
- **Postconditions:** One Business is stored in the data file.
- **Rules:** BR-01, BR-07.

**UC-02 Record a sale**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps "+ Sale".
- **Main flow:** (1) System opens Add Entry in sale mode with the date set to today. (2) Owner enters the amount and picks a category; the note is optional. (3) Owner taps Save. (4) System converts the amount to cents and validates the entry. (5) System creates a Sale, adds it to the list and saves the file. (6) System returns to Home with the updated totals and a short confirmation.
- **Alternative flows:** 4a Amount is empty, zero, negative or not a number: message, nothing saved. 4b Amount is above R100 000: dialog asks "Is R… correct?"; Owner confirms or edits. 4c Date is in the future: message, nothing saved. 5a The file cannot be written: message, the entry stays on screen and nothing is lost.
- **Postconditions:** A Sale exists; totals include it.
- **Rules:** BR-02, BR-03, BR-04, BR-07.

**UC-03 Record an expense**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps "- Cost".
- **Main flow:** As UC-02, in expense mode, with the expense categories. System creates an Expense.
- **Alternative flows:** Same as UC-02 (4a, 4b, 4c, 5a).
- **Postconditions:** An Expense exists; profit is reduced by its amount.
- **Rules:** BR-02, BR-03, BR-04, BR-07.

**UC-04 View dashboard**
- **Actor:** Business Owner. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** The app opens or Owner taps Home.
- **Main flow:** (1) System loads the data. (2) System calculates sales, expenses and profit for today, this week and this month, ignoring voided entries. (3) System shows the business name, the three periods and the "+ Sale" and "- Cost" buttons.
- **Alternative flows:** 3a No entries yet: system shows "Record your first sale". 1a The file is unreadable: go to UC-09.
- **Postconditions:** None.
- **Rules:** BR-05, BR-06.

**UC-05 View history**
- **Actor:** Business Owner. **Priority:** Must.
- **Preconditions:** A business exists.
- **Trigger:** Owner taps History.
- **Main flow:** (1) System lists all entries, newest first, showing kind, category, amount and date. (2) Voided entries are shown struck through with a "voided" label. (3) Owner scrolls and taps an entry to open its details.
- **Alternative flows:** 1a No entries: system shows "No entries yet".
- **Postconditions:** None.
- **Rules:** BR-03.

**UC-06 Void a transaction**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** The entry exists and is not voided.
- **Trigger:** Owner taps an entry in History, then Void.
- **Main flow:** (1) System opens an alert dialog asking for a reason. (2) Owner types a reason and confirms. (3) System marks the entry voided with the reason and saves the file. (4) System refreshes History and the totals.
- **Alternative flows:** 2a Reason is empty: message, dialog stays open. 2b Owner cancels: nothing changes. 3a The file cannot be written: message, the entry is not voided.
- **Postconditions:** The entry stays in the file, marked voided; totals exclude it.
- **Rules:** BR-03, BR-05, BR-07.

**UC-07 View readiness score**
- **Actor:** Business Owner. **Priority:** Should.
- **Preconditions:** A business exists.
- **Trigger:** Owner opens the readiness screen.
- **Main flow:** (1) System counts the days of data and the days with entries in the last 30 days. (2) System calculates the three factors in BR-08. (3) System shows the score (0 to 100), the three factor bars, and one plain tip based on the weakest factor, with the label "indicative only".
- **Alternative flows:** 1a Fewer than 7 days of data: system shows "Keep recording: X more days needed".
- **Postconditions:** None.
- **Rules:** BR-08.

**UC-08 View proof of trading summary**
- **Actor:** Business Owner. **Priority:** Should.
- **Preconditions:** At least one entry exists.
- **Trigger:** Owner opens More, then Proof of Trading.
- **Main flow:** (1) System builds a summary for the last 30 days: period, sales, expenses, net, days with entries, average daily sales. (2) System includes the readiness score (UC-07). (3) System shows the statement "Self-recorded and unaudited". (4) Owner may tap Copy to put a text version on the clipboard.
- **Alternative flows:** 1a No entries: system shows "Record some trading first".
- **Postconditions:** None.
- **Rules:** BR-09.

**UC-09 Recover from unreadable data file**
- **Actor:** Business Owner; Device Storage. **Priority:** Must.
- **Preconditions:** The app starts and the data file exists but cannot be read.
- **Trigger:** Loading raises a file or JSON error.
- **Main flow:** (1) System catches the error. (2) System copies the damaged file to `data.bad.json` (with a timestamp if one already exists). (3) System shows "We could not read your saved data. A copy was kept." (4) Owner taps OK. (5) System starts UC-01 with empty data.
- **Alternative flows:** 2a The copy fails: system shows "Could not protect your old data", does not overwrite the file, and stays on that screen.
- **Postconditions:** The damaged file is preserved; new data starts clean.
- **Rules:** BR-07, BR-10.

## 7. Entities

Persisted in one JSON file (`version`, `business`, `transactions`). Money is stored as integer cents. Dates are ISO text (`YYYY-MM-DD`).

### 7.1 Stored entities
| Entity | Attributes (type) | Constraints |
|---|---|---|
| **Business** | owner_name (text), business_name (text), business_type (text), start_date (date) | Exactly one per file; names 1 to 60 characters; start date not in the future |
| **Transaction** | id (text), kind (sale or expense), amount_cents (int), category (text), note (text), occurred_on (date), voided (bool), void_reason (text) | `id` unique; amount_cents greater than 0; occurred_on not in the future; never deleted; void_reason required when voided |

`kind` is written to the file so the right class can be rebuilt on load; in the code it comes from the object's class (Sale or Expense) through `kind()`, not from a field.

### 7.2 Derived objects (calculated, never stored)
| Object | Attributes (type) | Built by |
|---|---|---|
| **PeriodTotals** | sales_cents (int), expenses_cents (int), profit_cents (int), days_with_entries (int) | TransactionManager |
| **ReadinessScore** | score (int), consistency_pts (int), history_pts (int), profitability_pts (int), tip (text) | ReadinessCalculator |
| **ProofSummary** | period_start (date), period_end (date), sales_cents (int), expenses_cents (int), net_cents (int), active_days (int), avg_daily_sales_cents (int), readiness_score (int), statement (text) | SummaryBuilder |

### 7.3 Reference lists (constants in code, not entities)
- Business types: Spaza shop, Hair salon, Caterer, Market stall, Services, Other.
- Sale categories: Airtime, Groceries, Cooked food, Services, Other.
- Expense categories: Stock, Transport, Rent, Airtime/Data, Wages, Other.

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

`Category` is a concept here and a plain text value in the code (see section 7.3).

## 9. Class diagram (design, Python/Flet)

Layers: **Views** (Flet) call the **TransactionManager** and the calculators; the manager uses the **JsonDataStore** and the **Validator**; **Models** and **Derived objects** carry the data. Views never read the file directly. Every stored entity in section 7.1 and every derived object in section 7.2 appears below with the same fields.

```mermaid
classDiagram
  direction LR

  class Business {
    +str owner_name
    +str business_name
    +str business_type
    +str start_date
    +to_dict() dict
    +from_dict(data) Business
  }
  class Transaction {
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

  class Validator {
    +parse_amount(text) int
    +validate_date(text) str
    +validate_name(text) str
    +validate_reason(text) str
  }
  class JsonDataStore {
    +str path
    +load() dict
    +save(data) None
    +preserve_bad_file() str
  }
  class TransactionManager {
    +Business business
    +list transactions
    +load() None
    +save() None
    +set_business(business) None
    +add(tx) None
    +void(tx_id, reason) None
    +totals(start, end) PeriodTotals
    +recent(limit) list
  }
  class ReadinessCalculator {
    +compute(manager, today) ReadinessScore
  }
  class SummaryBuilder {
    +build(manager, today) ProofSummary
    +as_text(summary) str
  }

  class AppShell {
    +build() Control
    +navigate(route) None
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

  Transaction <|-- Sale
  Transaction <|-- Expense
  TransactionManager "1" o-- "0..*" Transaction
  TransactionManager "1" o-- "0..1" Business

  TransactionManager ..> JsonDataStore
  TransactionManager ..> Validator
  TransactionManager ..> PeriodTotals
  ReadinessCalculator ..> TransactionManager
  ReadinessCalculator ..> ReadinessScore
  SummaryBuilder ..> TransactionManager
  SummaryBuilder ..> ReadinessCalculator
  SummaryBuilder ..> ProofSummary

  AppShell --> SetupView
  AppShell --> HomeView
  AppShell --> AddEntryView
  AppShell --> HistoryView
  AppShell --> SummaryView

  SetupView ..> TransactionManager
  HomeView ..> TransactionManager
  AddEntryView ..> TransactionManager
  AddEntryView ..> Validator
  HistoryView ..> TransactionManager
  SummaryView ..> SummaryBuilder
```

**Traceability**

| Use case | Views | Classes used |
|---|---|---|
| UC-01 | SetupView | TransactionManager, Validator, Business |
| UC-02, UC-03 | AddEntryView | TransactionManager, Validator, Sale, Expense |
| UC-04 | HomeView | TransactionManager, PeriodTotals |
| UC-05 | HistoryView | TransactionManager, Transaction |
| UC-06 | HistoryView | TransactionManager, Validator |
| UC-07 | SummaryView | ReadinessCalculator, ReadinessScore |
| UC-08 | SummaryView | SummaryBuilder, ProofSummary |
| UC-09 | AppShell | JsonDataStore, TransactionManager |

## 10. Business rules

| ID | Rule |
|---|---|
| BR-01 | The owner name, business name and business type are required; names are 1 to 60 characters; the start date cannot be in the future. |
| BR-02 | Amounts are entered in rand and stored as integer cents. They must be greater than 0, with at most 2 decimal places. Above R100 000 the app asks the user to confirm. |
| BR-03 | Transactions are never deleted. A mistake is voided with a required reason; voided entries stay in the file and in History. |
| BR-04 | An entry's date defaults to today and cannot be in the future. |
| BR-05 | Voided entries are excluded from all totals. A Sale adds to profit and an Expense reduces it (`signed_amount`). |
| BR-06 | Today means the current date. This week runs from Monday to today. This month runs from the 1st to today. Profit = sales minus expenses. |
| BR-07 | Saving writes to a temporary file and then replaces the data file, so a failed save cannot corrupt existing data. Every file operation is inside try/except. |
| BR-08 | **Readiness score (0 to 100, indicative):** consistency up to 50 points (days with entries in the last 30 days divided by 30); history up to 30 points (days since the first entry, capped at 90, divided by 90); profitability 20 points if net profit over the last 30 days is above 0. Needs at least 7 days of data. Weights are placeholders. |
| BR-09 | The summary covers the last 30 days and always states "Self-recorded and unaudited". |
| BR-10 | A damaged data file is never overwritten or deleted; it is kept as `data.bad.json` before new data starts. |

## 11. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | Works fully offline; no network use and no special permissions. |
| NFR-02 | Opens and shows the dashboard in under 2 seconds with 1 000 transactions on a mid-range phone. |
| NFR-03 | Tap targets at least 48 px; numeric keyboard for amounts; icons are always paired with text. |
| NFR-04 | Runs on a PC for development and as an Android APK for testing. |
| NFR-05 | Calculation logic (totals, score, validation, save and load) has automated tests that pass before each build. |
| NFR-06 | The theme is set once on `page.theme`; spacing and colours are consistent across screens. |
| NFR-07 | Personal data stays on the device; the file is not shared by the app. |

## 12. Course requirement check

| Phase 3 requirement | Where it is met |
|---|---|
| Problem statement, target user, key features | Sections 1, 2 and the brief's persona |
| User flow or sketch, inclusive design, MoSCoW | The brief (flows, wireframes, inclusive design) and section 2 |
| At least one class modelling a real entity, with inheritance | Business, Transaction, Sale, Expense (section 9) |
| JSON persistence | JsonDataStore (sections 7 and 9) |
| try/except and friendly errors | BR-07, UC-09, Validator |
| Multi-view Flet UI with theme | Views in section 9, NFR-06 |
| Testing and peer feedback | Brief section 12; success measures G1 to G5 |
| README and APK | Brief sections 10, 14 |
