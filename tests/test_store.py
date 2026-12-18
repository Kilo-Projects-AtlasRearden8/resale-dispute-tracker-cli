from __future__ import annotations

from datetime import date, timedelta

from resale_tracker.models import Case
from resale_tracker.store import CaseStore, ValidationError


def _store(tmp_path):
    return CaseStore(data_dir=str(tmp_path / "data"))


def test_add_and_list(tmp_path):
    store = _store(tmp_path)
    store.add(
        Case(
            id="E1",
            platform="ebay",
            case_type="return",
            title="buyer return",
            deadline=(date.today() + timedelta(days=2)).isoformat(),
        )
    )
    cases = store.list()
    assert len(cases) == 1
    assert cases[0].status == "open"


def test_duplicate_id_rejected(tmp_path):
    store = _store(tmp_path)
    store.add(Case(id="E1", platform="ebay", case_type="return", title="t", deadline="2026-12-20"))
    try:
        store.add(Case(id="E1", platform="amazon", case_type="refund", title="t2", deadline="2026-12-21"))
    except ValidationError:
        return
    raise AssertionError("duplicate id was accepted")


def test_invalid_platform_rejected(tmp_path):
    store = _store(tmp_path)
    try:
        store.add(Case(id="E1", platform="etsy", case_type="return", title="t", deadline="2026-12-20"))
    except ValidationError:
        return
    raise AssertionError("invalid platform was accepted")


def test_invalid_deadline_rejected(tmp_path):
    store = _store(tmp_path)
    try:
        store.add(Case(id="E1", platform="ebay", case_type="return", title="t", deadline="not-a-date"))
    except ValidationError:
        return
    raise AssertionError("invalid deadline was accepted")


def test_close_and_remove(tmp_path):
    store = _store(tmp_path)
    store.add(Case(id="E1", platform="ebay", case_type="return", title="t", deadline="2026-12-20"))
    store.close("E1")
    assert store.get("E1").status == "closed"
    store.remove("E1")
    assert store.get("E1") is None
    try:
        store.remove("E1")
    except ValidationError:
        return
    raise AssertionError("removing missing case was accepted")


def test_status_report(tmp_path):
    store = _store(tmp_path)
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    store.add(Case(id="O1", platform="ebay", case_type="return", title="overdue", deadline=yesterday))
    store.add(Case(id="U1", platform="amazon", case_type="refund", title="upcoming", deadline=tomorrow))
    store.add(Case(id="C1", platform="ebay", case_type="return", title="closed", deadline=yesterday))
    store.close("C1")
    report = store.due(days=3)
    ids_overdue = [c.id for c in report["overdue"]]
    ids_upcoming = [c.id for c in report["upcoming"]]
    assert "O1" in ids_overdue
    assert "U1" in ids_upcoming
    assert "C1" not in ids_overdue and "C1" not in ids_upcoming


def test_persistence_roundtrip(tmp_path):
    store = _store(tmp_path)
    store.add(Case(id="P1", platform="amazon", case_type="item_not_received", title="missing item", deadline="2026-12-31"))
    store.save()
    store2 = _store(tmp_path)
    assert store2.get("P1") is not None
    assert store2.get("P1").title == "missing item"
