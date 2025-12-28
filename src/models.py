from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


def parse_github_datetime(value: str | None) -> datetime | None:
    """
    GitHub timestamps look like: '2025-12-15T08:52:06Z'
    Python's fromisoformat doesn't accept 'Z', so we convert it.
    """

    if not value:
        return None

    # Convert trailing 'Z' (UTC) to +00:00
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"

    try:
        dt = datetime.fromisoformat(value)

        # Ensure timezone-aware
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)

        return dt
    except ValueError:
        return None


@dataclass(frozen=True)
class Release:
    name: str
    tag: str
    published_at: datetime | None
    url: str
    prerelease: bool
    draft: bool
    body: str

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "Release":
        """
        Convert one GitHub release JSON dict into a strongly-typed Release object.
        """
        name = (data.get("name") or "").strip() or "(no name)"
        tag = (data.get("tag_name") or "").strip() or "(no tag)"
        published_at = parse_github_datetime(data.get("published_at"))
        url = (data.get("html_url") or "").strip() or "(no url)"
        prerelease = bool(data.get("prerelease", False))
        draft = bool(data.get("draft", False))
        body = (data.get("body") or "").strip()

        return cls(
            name=name,
            tag=tag,
            published_at=published_at,
            url=url,
            prerelease=prerelease,
            draft=draft,
            body=body,
        )
