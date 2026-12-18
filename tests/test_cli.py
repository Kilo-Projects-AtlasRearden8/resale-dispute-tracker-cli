from resale_tracker.cli import build_parser


def test_parser_choices():
    parser = build_parser()
    args = parser.parse_args(["add", "--platform", "ebay", "--type", "refund", "--id", "A1", "--title", "t", "--deadline", "2026-12-31"])
    assert args.platform == "ebay"
    assert args.case_type == "refund"
    args = parser.parse_args(["status", "--days", "7"])
    assert args.days == 7
