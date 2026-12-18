from __future__ import annotations

import json
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .models import CASE_TYPES, PLATFORMS, STATUSES, Case, now_iso


class ValidationError(ValueError):
    pass


class CaseStore:
    def __init__(self, data_dir: str | None = None) -> None:
        if data_dir is None:
            data_dir = os.environ.get("RESALE_DATA_DIR", "./data")
        self.path = Path(data_dir) / "cases.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._cases: dict[str, Case] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self._cases = {}
            return
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (json.JSONDecodeError, OSError):
            self._cases = {}
            return
        items = raw if isinstance(raw, list) else raw.get("cases", [])
        self._cases = {}
        for entry in items:
            if not isinstance(entry, dict):
                continue
            case = Case.from_dict(entry)
            if case.id:
                self._cases[case.id] = case

    def save(self) -> None:
        tmp = self.path.with_suffix(".json.tmp")
        payload = {"cases": [c.to_dict() for c in self._cases.values()]}
        with tmp.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp, self.path)

    def validate(self, platform: str, case_type: str, status: str, deadline: str) -> None:
        if platform not in PLATFORMS:
            raise ValidationError(f"platform must be one of {', '.join(PLATFORMS)}")
        if case_type not in CASE_TYPES:
            raise ValidationError(f"type must be one of {', '.join(CASE_TYPES)}")
        if status not in STATUSES:
            raise ValidationError(f"status must be one of {', '.join(STATUSES)}")
        if deadline:
            try:
                date.fromisoformat(deadline)
            except ValueError:
                raise ValidationError("deadline must be YYYY-MM-DD")

    def add(self, case: Case) -> None:
        self.validate(case.platform, case.case_type, case.status, case.deadline)
        if case.id in self._cases:
            raise ValidationError(f"case {case.id} already exists")
        case.created_at = now_iso()
        case.updated_at = now_iso()
        self._cases[case.id] = case
        self.save()

    def get(self, case_id: str) -> Case | None:
        return self._cases.get(case_id)

    def list(self, platform: str | None = None, status: str | None = None) -> list[Case]:
        result = list(self._cases.values())
        if platform:
            result = [c for c in result if c.platform == platform]
        if status:
            result = [c for c in result if c.status == status]
        result.sort(key=lambda c: (c.deadline, c.id))
        return result

    def update(
        self,
        case_id: str,
        *,
        platform: str | None = None,
        case_type: str | None = None,
        title: str | None = None,
        status: str | None = None,
        deadline: str | None = None,
        notes: str | None = None,
    ) -> Case:
        case = self._cases.get(case_id)
        if case is None:
            raise ValidationError(f"case {case_id} not found")
        if platform is not None:
            case.platform = platform
        if case_type is not None:
            case.case_type = case_type
        if title is not None:
            case.title = title
        if status is not None:
            case.status = status
        if deadline is not None:
            case.deadline = deadline
        if notes is not None:
            case.notes = notes
        self.validate(case.platform, case.case_type, case.status, case.deadline)
        case.updated_at = now_iso()
        self.save()
        return case

    def close(self, case_id: str) -> Case:
        case = self._cases.get(case_id)
        if case is None:
            raise ValidationError(f"case {case_id} not found")
        case.status = "closed"
        case.updated_at = now_iso()
        self.save()
        return case

    def remove(self, case_id: str) -> Case:
        case = self._cases.pop(case_id, None)
        if case is None:
            raise ValidationError(f"case {case_id} not found")
        self.save()
        return case

    def due(self, days: int) -> dict[str, list[Case]]:
        today = date.today()
        open_cases = [c for c in self._cases.values() if c.status != "closed" and c.deadline]
        overdue: list[Case] = []
        upcoming: list[Case] = []
        for case in open_cases:
            deadline = date.fromisoformat(case.deadline)
            if deadline < today:
                overdue.append(case)
            elif deadline <= date.fromordinal(today.toordinal() + days):
                upcoming.append(case)
        overdue.sort(key=lambda c: c.deadline)
        upcoming.sort(key=lambda c: c.deadline)
        return {"overdue": overdue, "upcoming": upcoming}
