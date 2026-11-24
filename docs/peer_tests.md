# Peer Testing Report: TillTrail Lite (asynchronous)

| | |
|---|---|
| **Project** | TillTrail Lite, FNB App Academy capstone |
| **App version tested** | Flet 1.1.2, run with `flet run` |
| **Prepared by** | Iphendule Sinalo Ndila |
| **Date feedback received** | [20 November 2026] |
| **Method** | Asynchronous: testers used the app on their own and answered five written questions |
| **Testers** | 2 (identified by initials only) |

## 1. Purpose of the test

To find out whether someone who has never seen the app can (a) understand what it is for, (b) understand its two least obvious labels, **Void** and **Proof**, (c) say what slowed them down, and (d) say whether they would use it.

Testers were given no instructions beyond the app's stated purpose: *a simple app for small cash traders to record sales and costs and see their profit.*

## 2. Testers

| ID | Initials | Relationship to the project | Would be a typical user? |
|---|---|---|---|
| T1 | KN | friend | yes |
| T2 | LB | friend | partly |

## 3. Questions asked

1. In your own words, what do you think this app does?
2. What was the most confusing or slowest part of using it?
3. In your own words, what do "Void" and "Proof" mean?
4. Would you use this app? Why or why not?
5. What would you change or add?

## 4. Responses 

### Tester 1: KN

1. > It’s a simple money-tracking app for small shops like spazas or tuck shops to write down what they spend and what they make each day, see if they are actually making profit, and build a record that could help when applying for funding.
2. > The Date picker on the New entry screen. When I’m adding a sale or cost quickly, popping up a calendar every time slows me down, and it’s not immediately obvious why I’d tap it unless I’m backdating an entry.
3. **Void:**

   > Cancelling a mistake entry (like typing R365 instead of R35) without just erasing it secretly—leaving a note on why it was wrong.

   **Proof:**

   > A summary or report showing you actually kept records of your sales and expenses over time so someone else (like a lender or grant program) can trust your numbers.
4. > I’d try it because it uses Rands (R) and categories I recognise (Stock, Transport, Wages, Airtime/Data, Groceries).
5. > Nothing

### Tester 2: LB

1. > It helps small business owners set up their shop profile, log sales and costs with categories and dates, review transaction history, and generate a basic profit and trading-readiness summary.
2. > Nothing. The design is simple and straight forward
3. **Void:**

   > Cancelling an entry officially because of an error or cancelled transaction, with a reason written down so your records stay honest.

   **Proof:**

   > A summary showing your sales, expenses, days with entries, average daily sales, and readiness score so you have proof of business activity.
4. > I’d consider it if I’m starting out and currently using a notebook.
5. > Add a confirmation option when entering amounts.

## 5. Results at a glance

Judged against the intended meanings in the project specification (FSSB):

| Check | KN | LB | Result |
|---|---|---|---|
| Understood the app's purpose | Yes | Yes | **2 of 2** |
| Explained **Void** correctly (cancel with a reason; not erased) | Yes | Yes | **2 of 2** |
| Explained **Proof** correctly (summary of records to show others) | Yes | Yes | **2 of 2** |
| Reported something slow or confusing | Yes (date picker) | No | **1 of 2** |
| Would try or use the app | Yes | Yes (if starting out) | **2 of 2** |
| Suggested a change | No | Yes (amount confirmation) | **1 of 2** |
| Reported a crash or error | No | No | **None reported** |

## 6. Findings, analysis and decisions

| # | Finding | Source | Type | Impact | Analysis | Proposed action | Status |
|---|---|---|---|---|---|---|---|
| F1 | Both testers understood the purpose without help, and both described the funding-record use or the readiness summary | KN Q1, LB Q1 | Positive | n/a | The problem statement and the home screen communicate the intended purpose | None | n/a |
| F2 | Both testers explained **Void** and **Proof** correctly | KN Q3, LB Q3 | Positive | n/a | The two least obvious labels work for these users | Keep the labels | n/a |
| F3 | The date control on the New entry screen slows quick entry and its purpose is unclear unless the user is backdating | KN Q2 | Usability | Medium (affects speed of entry) | Today is already the default, but the control looks like a step the user must take | Show "Today" as plain text with a small "Change date" action; open the picker only when tapped | [Not started / Done] |
| F4 | A confirmation option when entering amounts | LB Q5 (related example in KN Q3: R365 typed instead of R35) | Suggestion | Medium (prevents typing mistakes) | The app confirms only above R100 000, so a slip such as R365 for R35 passes silently. A confirmation on every entry would conflict with F3 (speed). Void already gives a safe way to correct a mistake | Add a quick **Undo** on the saved message, or ask for confirmation only when an amount is far above the user's recent entries | [Not started / Done] |
| F5 | Rands and familiar categories made the app feel relevant; LB would try it when moving off a notebook | KN Q4, LB Q4 | Positive | n/a | Supports the assumption that plain English and local categories suit the target user | None | n/a |

**Impact scale:** High = prevents a task or loses data; Medium = slows a task or risks a mistake; Low = cosmetic.

**Design trade-off recorded:** F3 asks for fewer steps and F4 asks for a safety check. The chosen approach should protect against typing errors without adding a step to every entry (Undo, or confirmation only for unusual amounts).

## 7. Changes made after feedback

| Change | Linked finding | Done on | How it was checked |
|---|---|---|---|
| [Describe the change you made] | F3 | [date] | [e.g. recorded a sale and counted the taps] |
| [Describe the change you made] | F4 | [date] | [e.g. added tests, entered R365 and R35] |

## 8. Limitations of this round

- **Asynchronous, not observed.** The testers were not watched, so hesitations, time to complete a task and the exact path through the screens were not recorded. The measures G1 (time to record a sale), G2 (tasks completed unaided) and G3 (crashes during testing) therefore cannot be reported from this round.
- **Two testers only**, and they are friends. They may not represent a busy spaza owner on an older phone.
- Only the five questions above were asked.

## 10. Summary

Two testers understood the purpose, the Void label and the Proof label without help, and both would try the app. Two usability points came out of this round: the date control slows quick entry (F3), and amount typing mistakes are not caught early (F4). Both are small and are addressed by the actions above. An observed second round is needed to measure speed and task completion.