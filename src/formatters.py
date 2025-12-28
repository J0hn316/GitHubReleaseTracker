from __future__ import annotations

from datetime import datetime
from typing import Iterable

from models import Release


def _human_date(dt: datetime | None) -> str:
    if dt is None:
        return "(No date)"

    return dt.astimezone().strftime("%Y-%m-%d %H:%M %Z")


def _truncate(text: str, max_chars: int) -> str:
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "..."


def format_release(r: Release, show_body: bool, body_chars: int) -> str:
    published = _human_date(r.published_at)

    flags: list[str] = []
    if r.draft:
        flags.append("DRAFT")
    if r.prerelease:
        flags.append("PRERELEASE")

    flag_str = f" ({', '.join(flags)})" if flags else ""

    lines = [
        f"- {r.name} [{r.tag}] {published}{flag_str}",
        f"  {r.url}",
    ]

    if show_body:
        snippet = _truncate((r.body or "").strip().replace("\r\n", "\n"), body_chars)
        if snippet:
            lines.append(f"  Notes: {snippet}")

    return "\n".join(lines) + "\n"


def format_releases(
    releases: Iterable[Release],
    limit: int,
    show_body: bool,
    body_chars: int,
) -> str:
    out: list[str] = []
    count = 0

    for r in releases:
        if count >= limit:
            break

        out.append(format_release(r, show_body=show_body, body_chars=body_chars))
        count += 1

    return "\n".join(out).rstrip() + ("\n" if out else "")
