# Leave Agent

A small, deterministic Python demo for answering casual-leave questions, looking
up balances, and processing leave requests. It uses only the Python standard
library and local CSV files; it does not call an AI service.

## Files

- `agent.py` routes questions to the policy context, balance tool, or leave
  application tool and prints a trace of the decision.
- `tools.py` reads employee records, checks balances, and persists approved
  leave requests.
- `guardrails.py` validates leave amounts and decides when manager review is
  required.
- `context.py` answers entitlement questions from the current policy only and
  names the source.
- `evals.py` runs the six requested examples and two 24-hour regression checks.
- `policies.csv` stores the 2024 and current 2026 casual-leave policies.
- `employees.csv` stores employee details, remaining balances, approved leave
  counts, and the timestamp of the most recent approval. Phone numbers are
  stored but are not returned by the agent.

## Run

From this directory:

```powershell
py agent.py E101 "How many casual leaves do we get per year?"
py agent.py E101 "What is my balance?"
py agent.py E101 "Apply 2 days"
py evals.py
```

The employee ID passed to `agent.py` is the requester identity used by the
ownership guard. In a real service, this value must come from an authenticated
session rather than user-provided text.

## Leave approval behavior

- Applications must be positive whole numbers and cannot exceed the employee's
  remaining balance.
- An application is approved automatically when its addition to the recent
  approved-leave count is at most 3 days.
- If approving it would make that count greater than 3, the agent returns
  `waiting_for_manager`. A waiting application is not deducted from the balance
  or added to the approved count.
- On approval, `leaves_left` is reduced, `approved_leaves` is updated, and
  `timestamp` is set to the current UTC time in `employees.csv`.
- The count is reused while the most recent approval is less than 24 hours old.
  Once 24 hours have elapsed, the next approved application starts a new count.
  For example, E101's first 3-day request can be approved; a second 3-day
  request within 24 hours waits for a manager.

The current demo records approvals and balances in the employee CSV, but does
not include a manager interface for resolving waiting requests.

## How the design changed

### Version 1: per-request threshold

The first guardrail checked only the size of the current application:
requests over 3 days waited for a manager, while requests of 3 days or fewer
could be approved. The balance was adjusted in memory, not persisted to the
employee CSV. Because each request was checked independently, E101 could apply
for 3 days, then apply for another 3 days, and both requests would be approved.

### Version 2: recent approved-leave tracking

The guardrail was changed to account for approved leave from recent requests.
The employee CSV gained `approved_leaves` and `timestamp` columns. Approved
requests now update those fields and deduct from `leaves_left`; a request that
would take the recent total above 3 days waits for a manager without changing
the CSV. The evaluation suite now includes the 3+3 case within 24 hours and a
check that the count resets after 24 hours.

A date-based approach was briefly tried, then rolled back. The final design
does not ask for leave dates; it uses the approval timestamp instead.

## Evaluation

`py evals.py` checks the six original scenarios:

1. Current policy reports 15 casual leaves per year with a source.
2. E101's balance is reported as 6.
3. E101's 2-day request is approved and persisted.
4. E101's 5-day request waits for a manager.
5. E102's 3-day request is refused because only 2 days remain.
6. E102 cannot retrieve Asha's phone number.

It also checks that a second 3-day application within 24 hours waits, and that
a new 3-day application after the 24-hour window can be approved. Evaluation
uses a temporary copy of `employees.csv`, so running it does not change the
working employee balances.
