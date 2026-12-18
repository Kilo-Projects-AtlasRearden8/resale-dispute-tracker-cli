STATUS
======

What was built
--------------
A local-first Python CLI (resale-tracker) for eBay and Amazon resellers to track cases, returns, and refunds with response deadlines.

- resale_tracker/models.py: Case dataclass; platforms ebay/amazon; types return/refund/item_not_received; statuses open/responded/closed
- resale_tracker/store.py: JSON storage in data/cases.json (or RESALE_DATA_DIR / --data-dir), atomic writes, add/list/close/remove, status report of overdue and upcoming deadlines, validation of inputs
- resale_tracker/cli.py: argparse CLI with add, list, status, close, remove subcommands
- resale_tracker/__main__.py: `python3 -m resale_tracker` entry point
- tests/test_store.py: 8 pytest tests covering add/list, duplicate id rejection, invalid platform/deadline rejection, close/remove, status report, persistence round-trip
- README.md: Usage section with copy-paste commands, command reference, data storage, tests, license, Asdale Dynamics, LLC credit
- LICENSE: MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- idea.md: product framing with VERDICT: BUILD

How to run
----------
```
python3 -m resale_tracker add --platform ebay --type return --id E123 --title "Buyer return" --deadline 2026-12-20
python3 -m resale_tracker status
python3 -m resale_tracker list --status open
python3 -m resale_tracker close --id E123
```
Data goes to data/cases.json. Override with RESALE_DATA_DIR or --data-dir.

Verification results
--------------------
- python3 -m pytest -q: 8 passed (offline, no network)
- Manual CLI smoke test: add two cases (ebay return, amazon refund), status lists upcoming deadlines, list shows both, close removes one from status, status shows only the remaining open case
- python3 --version: 3.13.5, pytest 9.1.1

Known gaps
----------
- Single-user local JSON file; no file locking for concurrent writers
- Deadlines are compared against the system date; no reminders/notifications
- Case types and platforms are labels only; no eBay/Amazon API fetching (intentionally, no API keys)
- No GUI or web interface; CLI only
