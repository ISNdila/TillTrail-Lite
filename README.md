# TillTrail Lite

**An offline app that helps small cash traders record sales and costs, see their profit, and copy a simple "Proof of Trading" summary to show a funder or adviser.**

Built with Python and [Flet](https://flet.dev) as a capstone project for the FNB App Academy.

> **Status:** the app runs on a PC (`flet run`) and in the browser (`flet run --web`), and the 28 logic tests pass. The **Android APK has not been built yet**, and trader tests are still to be recorded (see [Testing status](#testing-status)).
 
---

## The problem

Informal township traders who sell for cash keep no usable records, so they cannot tell whether they are making a profit and cannot show their trading history to a funder or adviser.

TillTrail Lite lets an owner record a sale or a cost in a few taps, see profit for today, this week and this month, and build up a record over time. Everything stays on the phone.

## Features

| Area | What it does |
|---|---|
| **Set up** | One-time form: owner name, business name, business type, trading start date |
| **Record a sale or cost** | Amount, category chips, optional note and date; a confirmation appears for amounts above R100 000 |
| **Dashboard** | Profit for Today, This week or This month, with sales and costs, a readiness teaser and the latest entries |
| **History** | Entries grouped by day with a day net; filters for All, Sales, Costs and Voided; 100 entries at a time |
| **Void, never delete** | A mistake is voided with a reason; it stays in history and is left out of every total |
| **Readiness score** | An indicative 0 to 100 score from three factors (consistency, history, profitability); shown after 7 days of data |
| **Proof of Trading** | A 30-day summary marked "Self-recorded and unaudited", with a button that copies a plain-text version to paste into a message |
| **Safe storage** | Atomic saves, rollback if a save fails, and a recovery screen that keeps a copy of a damaged file |

## Screenshots

Add your screenshots to `docs/screenshots/` and link them here:

| Setup | Home | New entry | History | Proof of Trading |
|---|---|---|---|---|
| `docs/screenshots/setup.png` | `docs/screenshots/home.png` | `docs/screenshots/add.png` | `docs/screenshots/history.png` | `docs/screenshots/proof.png` |

## Requirements

- Python 3.10 or newer
- Flet **1.1.2** (pinned in `requirements.txt` and `pyproject.toml`; use this exact version, because Flet's API changes between releases)
- pytest 8 or newer (for the tests)
## Getting started

```bash
# 1. Get the code
git clone <your-repo-url>
cd tilltrail
 
# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
 
# 3. Install dependencies
pip install -r requirements.txt
 
# 4. Run the app (always from the project folder)
flet run main.py                # desktop window, phone-sized
flet run --web main.py          # in your browser
```

### Run the tests
```bash
pytest
```
The tests cover the logic layer only (validation, models, manager, storage, readiness, summary). They need no screen and never touch your real data.

## Using the app

1. **First launch:** fill in the Setup screen and tap Save.
2. **Record a sale:** on Home tap **Sale**, type the amount, tap a category, tap **Save sale**.
3. **Record a cost:** tap **Cost** and do the same. You can also switch Sale and Cost on the New entry screen.
4. **See your profit:** Home shows Today, This week and This month; tap a tab to change the period.
5. **Fix a mistake:** open **History**, tap the entry, tap **Void entry** and give a reason.
6. **Show your trading record:** open **Proof**, check the summary and the readiness score, then tap **Copy** and paste the text into WhatsApp or an email.
   The readiness score and the summary are **indicative only**. They are based on what you recorded yourself and are not a credit score or audited statements.

## Data and privacy

- All data is saved in one file, `data.json`, on your own device. The app has **no network code** and shares nothing; you decide what to copy and send.
- Where the file lives:
    - **PC:** `~/.tilltrail/data.json` (on Windows, `C:\Users\<you>\.tilltrail\data.json`)
    - **Phone app:** Flet's app storage folder (the path in the `FLET_APP_STORAGE_DATA` variable)
- If the file is damaged, the app copies it to `data.bad.json` (or `data.bad.<timestamp>.json`) in the same folder and never overwrites it.
- To start again on a PC, close the app and delete `~/.tilltrail/data.json`.
  Data format:

```json
{
  "version": 1,
  "business": {"owner_name": "Nomsa", "business_name": "Nomsa's Spaza",
               "business_type": "Spaza shop", "start_date": "2026-01-15"},
  "transactions": [
    {"id": "9f2c41ab07de", "kind": "Sale", "amount_cents": 3500, "category": "Airtime",
     "note": "", "occurred_on": "2026-11-20", "voided": false, "void_reason": ""}
  ]
}
```
Money is stored as whole cents so addition is exact.

## Project structure

```text
tilltrail/
├── main.py            # entry point: theme, AppShell (navigation, toasts), first-screen logic
├── constants.py       # business types, categories, money formatting
├── theme.py           # colours, spacing, icons, apply_theme()
├── models.py          # Business, Transaction (abstract), Sale, Expense
├── results.py         # PeriodTotals, ReadinessScore, ProofSummary (calculated, never stored)
├── validator.py       # Validator, ValidationError
├── data_store.py      # JsonDataStore, DataFileError (the only module that touches the disk)
├── manager.py         # TransactionManager (rules, saving, totals)
├── readiness.py       # ReadinessCalculator
├── summary.py         # SummaryBuilder
├── views/
│   ├── helpers.py     # shared UI building blocks and date helpers
│   ├── setup_view.py
│   ├── home_view.py
│   ├── add_entry_view.py
│   ├── history_view.py
│   ├── summary_view.py
│   └── recovery_view.py
├── tests/
│   └── test_logic.py  # 28 unit tests, no Flet needed
├── assets/            # icon.png; optional fonts/Inter.ttf
├── docs/
│   ├── FSSB_TillTrail_Lite.md
│   ├── peer_tests/
│   ├── screenshots/
│   ├── demo_script.md
│   └── technical_writeup.md
├── requirements.txt
├── pyproject.toml
└── .gitignore
```

## How it works

```
Views (Flet screens)  ->  TransactionManager  ->  JsonDataStore  ->  data.json
        |                  |  uses Validator          (atomic save)
        |                  +-- Sale / Expense / Business models
        +-> ReadinessCalculator, SummaryBuilder (read the manager, return results)
```

- **Views never touch the file.** They call the manager and the calculators through the shared `AppShell`.
- **The logic layer has no Flet imports**, so it is tested without a screen.
- **`Sale` and `Expense` inherit from `Transaction`.** `signed_amount()` is positive for a sale and negative for a cost.
## Business rules in short

- Amounts: greater than R0, at most 2 decimals, at most R10 million; amounts above R100 000 ask for confirmation.
- Dates cannot be in the future.
- Entries are voided, never deleted; voided entries are excluded from totals.
- Week runs Monday to today; month runs from the 1st to today.
- Readiness: consistency 50 points, history 30, profitability 20; needs 7 days of data.
- A save is written to a temporary file and then swapped in; if it fails, the change is rolled back.
  The full specification, with use cases, entities and class diagrams, is in [`docs/FSSB_TillTrail_Lite.md`](docs/FSSB_TillTrail_Lite.md).

## Building the Android APK (not yet verified)

Add a `[tool.flet]` block to `pyproject.toml` (check the field names against your course notes and the Flet docs for version 1.1.2):

```toml
[tool.flet]
org = "com.yourname"
product = "TillTrail Lite"
company = "Your Name"
copyright = "Copyright (C) 2026 Your Name"
```

Then, from the project folder:

```bash
flet build apk
```

The first build downloads the Android tooling and can take a while; it may be blocked on a locked-down lab PC. After a successful build, install the APK on a phone and check that data survives closing and reopening the app.

## Testing status

| Check | Status |
|---|---|
| 28 unit tests (logic layer) | Passing |
| Static check (`pyflakes`) | Clean |
| All screens import against Flet 1.1.2 (screens were also exercised, per the implementation notes) | Done |
| Runs with `flet run` and `flet run --web` | Done |
| Android APK build and install | **Not done** |
| Dashboard speed with 1 000 entries on a real phone | **Not done** |
| Peer tests (2 rounds) and real-trader tests | **Not done**: record results in `docs/peer_tests/` |

## Known limitations and roadmap

- The Android Back button currently exits the app instead of returning to Home.
- The business profile cannot be edited after setup.
- Accessibility needs a pass (screen-reader labels, contrast of grey text).
- The views are only smoke-tested; there are no UI regression tests.
- The readiness weights are placeholders and have not been reviewed by an adviser or lender.
- **Backlog:** customer credit book, formalisation checklist, funding match, share and consent log, backup and restore screen, PDF export.
## Troubleshooting

| Problem | Fix |
|---|---|
| `flet: command not found` | Activate the virtual environment and run `pip install -r requirements.txt` |
| Errors about unknown Flet functions | You are on a different Flet version; run `pip install flet==1.1.2` |
| `ModuleNotFoundError` when running pytest | Run `pytest` from the project folder (the `pyproject.toml` sets the path) |
| The app opens on a "could not read your saved data" screen | The file was damaged. A copy was kept as `data.bad.json`; tap OK to start again |
| The Copy button does nothing in the browser | Browsers can block clipboard access; allow clipboard permission or use the desktop app |

## Acknowledgements and licence

Capstone project for the FNB App Academy. Persona and examples are illustrative and not real customers.
**Licence:** All rights reserved.

## Disclaimer

TillTrail Lite is a record-keeping aid. Its readiness score and Proof of Trading summary are self-recorded, unaudited and indicative only. They are not tax, legal or credit advice and are not a credit score.
 