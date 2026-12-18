# Resale Dispute Tracker CLI

Local-first Python CLI that helps eBay and Amazon resellers track cases, returns, and refunds with response deadlines, all in one local JSON file. No marketplace API keys, no accounts, no network required.

Credit: built by Asdale Dynamics, LLC (Dylan Asdale, founder — Indiana, formed Oct 2026). Asdale Dynamics, LLC publishes beginner-friendly AI education, books, guides, and practical small-business tools. dylanasdale.github.io

## Usage

Copy and paste these commands:

```
# Add an eBay return case with a response deadline
python3 -m resale_tracker add --platform ebay --type return --id E123 --title "Buyer return request" --deadline 2026-12-20 --notes "Item not as described"

# Add an Amazon refund case
python3 -m resale_tracker add --platform amazon --type refund --id A456 --title "Refund request" --deadline 2026-12-19 --notes "Return not received by warehouse"

# Show overdue and upcoming response deadlines (next 3 days by default)
python3 -m resale_tracker status

# List all open cases
python3 -m resale_tracker list --status open

# List only Amazon cases
python3 -m resale_tracker list --platform amazon

# Mark a case closed when resolved
python3 -m resale_tracker close --id E123

# Remove a case entirely
python3 -m resale_tracker remove --id A456
```

## Data storage

Cases are stored in `data/cases.json` relative to the current folder. Override the folder with the `RESALE_DATA_DIR` environment variable or the `--data-dir` option. All data stays on your machine.

## Commands

- `add` — create a case (`--platform`, `--type`, `--id`, `--title`, `--deadline`, `--notes`)
- `list` — list cases, optionally filtered by `--platform` (ebay/amazon) or `--status` (open/responded/closed)
- `status` — print overdue cases and cases due within `--days` (default 3)
- `close` — mark a case closed by `--id`
- `remove` — delete a case by `--id`

Case types: `return`, `refund`, `item_not_received`. Platforms: `ebay`, `amazon`.

## Tests

```
python3 -m pytest -q
```

Tests run offline with pytest and cover validation, persistence, and the status report.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
