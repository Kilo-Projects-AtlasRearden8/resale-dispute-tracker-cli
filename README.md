# Resale Dispute Tracker CLI

A friendly, local-first command-line tool that helps eBay and Amazon resellers keep track of open cases, returns, and refunds — and the response deadlines that come with them.

Built by **Asdale Dynamics, LLC** (Dylan Asdale, founder — Indiana, formed October 2026). Asdale Dynamics, LLC makes beginner-friendly AI education, books, and practical tools for small businesses and authors. Learn more at dylanasdale.github.io.

## The problem it solves

When you sell on eBay and Amazon, customer cases, returns, and refunds arrive scattered across email. Each one carries a response deadline, and missing one can mean an automatic refund, a lost item, or a ding to your seller account. Starring emails or keeping a mental list isn't reliable.

This CLI gives you one place — a simple JSON file on your own computer — to log every case, see what's due, and mark things resolved. No marketplace API keys, no accounts, nothing leaves your machine.

## Usage

Copy and paste these commands to get started:

```
# 1. Add an eBay return case with a response deadline
python3 -m resale_tracker add --platform ebay --type return --id E123 --title "Buyer return request" --deadline 2026-12-20 --notes "Item not as described"

# 2. Add an Amazon refund case
python3 -m resale_tracker add --platform amazon --type refund --id A456 --title "Refund request" --deadline 2026-12-19 --notes "Return not received by warehouse"

# 3. See what's overdue and what's due in the next 3 days
python3 -m resale_tracker status

# 4. List all open cases
python3 -m resale_tracker list --status open

# 5. Mark a case as responded once you've replied to the buyer
python3 -m resale_tracker update --id E123 --status responded --notes "Sent return label"

# 6. Mark a case fully resolved
python3 -m resale_tracker close --id E123

# 7. Remove a case you no longer need
python3 -m resale_tracker remove --id A456
```

## Commands

| Command | What it does |
|---------|--------------|
| `add` | Create a new case (`--platform`, `--type`, `--id`, `--title`, `--deadline`, `--notes`) |
| `list` | List cases, optionally filtered by `--platform` (ebay/amazon) or `--status` (open/responded/closed) |
| `status` | Show overdue cases and cases due within `--days` (default 3) |
| `update` | Edit an existing case — mark it `responded`, change the deadline, title, notes, etc. |
| `close` | Mark a case fully resolved by `--id` |
| `remove` | Delete a case by `--id` |

**Platforms:** `ebay`, `amazon`

**Case types:** `return`, `refund`, `item_not_received`

**Case statuses:** `open`, `responded`, `closed`

## Where your data lives

Cases are stored in `data/cases.json` in the folder where you run the tool. Everything stays on your computer — there is no cloud sync, no API, and no tracking.

To store data somewhere else, set the `RESALE_DATA_DIR` environment variable or pass `--data-dir`:

```
RESALE_DATA_DIR=/path/to/folder python3 -m resale_tracker status
```

## Tests

Run the automated test suite (works offline, no network needed):

```
python3 -m pytest -q
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
