from __future__ import annotations

from resale_tracker.cli import run


def _run(monkeypatch, tmp_path, argv, capsys):
    monkeypatch.setenv("RESALE_DATA_DIR", str(tmp_path / "data"))
    return run(argv)


def test_cli_add_and_status(monkeypatch, tmp_path, capsys):
    assert _run(monkeypatch, tmp_path, ["add", "--platform", "ebay", "--type", "return", "--id", "E1", "--title", "Buyer return", "--deadline", "2026-12-20"], capsys) == 0
    assert _run(monkeypatch, tmp_path, ["add", "--platform", "amazon", "--type", "refund", "--id", "A1", "--title", "Refund", "--deadline", "2026-12-19"], capsys) == 0
    code = _run(monkeypatch, tmp_path, ["status", "--days", "3"], capsys)
    out = capsys.readouterr().out
    assert code == 0
    assert "E1" in out
    assert "A1" in out


def test_cli_update_marks_responded(monkeypatch, tmp_path, capsys):
    _run(monkeypatch, tmp_path, ["add", "--platform", "ebay", "--type", "return", "--id", "E1", "--title", "t", "--deadline", "2026-12-20"], capsys)
    code = _run(monkeypatch, tmp_path, ["update", "--id", "E1", "--status", "responded"], capsys)
    out = capsys.readouterr().out
    assert code == 0
    assert "updated E1" in out
    code = _run(monkeypatch, tmp_path, ["list", "--status", "responded"], capsys)
    out = capsys.readouterr().out
    assert code == 0
    assert "E1" in out


def test_cli_close_then_status_excludes(monkeypatch, tmp_path, capsys):
    _run(monkeypatch, tmp_path, ["add", "--platform", "amazon", "--type", "item_not_received", "--id", "A1", "--title", "missing", "--deadline", "2026-12-18"], capsys)
    _run(monkeypatch, tmp_path, ["close", "--id", "A1"], capsys)
    code = _run(monkeypatch, tmp_path, ["status"], capsys)
    out = capsys.readouterr().out
    assert code == 0
    assert "no upcoming or overdue deadlines" in out


def test_cli_invalid_platform_errors(monkeypatch, tmp_path, capsys):
    code = _run(monkeypatch, tmp_path, ["add", "--platform", "etsy", "--type", "return", "--id", "X1", "--title", "t", "--deadline", "2026-12-20"], capsys)
    assert code == 2
    err = capsys.readouterr().err
    assert "error:" in err or "invalid choice" in err
