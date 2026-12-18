from __future__ import annotations

import argparse
import sys
from datetime import date
from typing import Any

from .models import CASE_TYPES, PLATFORMS, STATUSES, Case
from .store import CaseStore, ValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resale-tracker",
        description="Track eBay and Amazon cases, returns, and refunds with response deadlines.",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="Directory for cases.json (default: ./data, or RESALE_DATA_DIR)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a new case")
    add.add_argument("--platform", required=True, choices=list(PLATFORMS))
    add.add_argument("--type", dest="case_type", required=True, choices=list(CASE_TYPES))
    add.add_argument("--id", dest="case_id", required=True)
    add.add_argument("--title", required=True)
    add.add_argument("--deadline", required=True, help="Response deadline YYYY-MM-DD")
    add.add_argument("--notes", default="")

    list_p = sub.add_parser("list", help="List cases")
    list_p.add_argument("--platform", choices=list(PLATFORMS))
    list_p.add_argument("--status", choices=list(STATUSES))

    status = sub.add_parser("status", help="Show overdue and upcoming response deadlines")
    status.add_argument("--days", type=int, default=3)

    close = sub.add_parser("close", help="Mark a case closed")
    close.add_argument("--id", dest="case_id", required=True)

    remove = sub.add_parser("remove", help="Remove a case")
    remove.add_argument("--id", dest="case_id", required=True)

    update = sub.add_parser("update", help="Edit an existing case (mark responded, change deadline, etc.)")
    update.add_argument("--id", dest="case_id", required=True)
    update.add_argument("--platform", choices=list(PLATFORMS))
    update.add_argument("--type", dest="case_type", choices=list(CASE_TYPES))
    update.add_argument("--title")
    update.add_argument("--status", choices=list(STATUSES))
    update.add_argument("--deadline", help="Response deadline YYYY-MM-DD")
    update.add_argument("--notes")

    return parser


def format_case(case: Any) -> str:
    return (
        f"{case.id:14} {case.platform:7} {case.case_type:18} "
        f"{case.status:9} {case.deadline:10} {case.title}"
    )


def cmd_add(args: Any, store: CaseStore) -> None:
    case = Case(
        id=args.case_id,
        platform=args.platform,
        case_type=args.case_type,
        title=args.title,
        status="open",
        deadline=args.deadline,
        notes=args.notes,
    )
    store.add(case)
    print(f"added {case.id}")


def cmd_list(args: Any, store: CaseStore) -> None:
    cases = store.list(platform=args.platform, status=args.status)
    if not cases:
        print("no cases")
        return
    print("id          platform type              status   deadline   title")
    for case in cases:
        print(format_case(case))


def cmd_status(args: Any, store: CaseStore) -> None:
    report = store.due(args.days)
    today = date.today().isoformat()
    if report["overdue"]:
        print(f"OVERDUE (as of {today}):")
        print("id          platform type              status   deadline   title")
        for case in report["overdue"]:
            print(format_case(case))
        print()
    if report["upcoming"]:
        print(f"DUE WITHIN {args.days} DAYS (as of {today}):")
        print("id          platform type              status   deadline   title")
        for case in report["upcoming"]:
            print(format_case(case))
        print()
    if not report["overdue"] and not report["upcoming"]:
        print("no upcoming or overdue deadlines")


def cmd_close(args: Any, store: CaseStore) -> None:
    case = store.close(args.case_id)
    print(f"closed {case.id}")


def cmd_remove(args: Any, store: CaseStore) -> None:
    case = store.remove(args.case_id)
    print(f"removed {case.id}")


def cmd_update(args: Any, store: CaseStore) -> None:
    changes = {
        key: getattr(args, key)
        for key in ("platform", "case_type", "title", "status", "deadline", "notes")
        if getattr(args, key) is not None
    }
    if not changes:
        print("nothing to update")
        return
    case = store.update(args.case_id, **changes)
    print(f"updated {case.id}")


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "status": cmd_status,
    "close": cmd_close,
    "remove": cmd_remove,
    "update": cmd_update,
}


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    store = CaseStore(args.data_dir)
    try:
        COMMANDS[args.command](args, store)
    except ValidationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
