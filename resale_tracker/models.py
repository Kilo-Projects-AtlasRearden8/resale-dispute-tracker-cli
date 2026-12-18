from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

PLATFORMS = ("ebay", "amazon")
CASE_TYPES = ("return", "refund", "item_not_received")
STATUSES = ("open", "responded", "closed")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Case:
    id: str
    platform: str
    case_type: str
    title: str
    status: str = "open"
    deadline: str = ""
    created_at: str = field(default_factory=now_iso)
    updated_at: str = field(default_factory=now_iso)
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Case":
        return cls(
            id=str(data.get("id", "")),
            platform=str(data.get("platform", "")),
            case_type=str(data.get("case_type", "")),
            title=str(data.get("title", "")),
            status=str(data.get("status", "open")),
            deadline=str(data.get("deadline", "")),
            created_at=str(data.get("created_at", now_iso())),
            updated_at=str(data.get("updated_at", now_iso())),
            notes=str(data.get("notes", "")),
        )
