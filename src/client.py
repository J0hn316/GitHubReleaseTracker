from __future__ import annotations

import requests
from typing import Any
from datetime import datetime, timezone


GITHUB_API_BASE = "https://api.github.com"


def _rate_limit_hint(res: requests.Response) -> str:
    remaining = res.headers.get("X-RateLimit-Remaining")
    # unix epoch seconds
    reset = res.headers.get("X-RateLimit-Reset")

    if remaining is None or reset is None:
        return ""

    try:
        reset_dt = datetime.fromtimestamp(int(reset), tz=timezone.utc)
        return f" Rate limit remaining: {remaining}. Resets at {reset_dt.isoformat()}."
    except Exception:
        return f" Rate limit remaining: {remaining}."


def fetch_releases(owner: str, repo: str, user_agent: str) -> list[dict[str, Any]]:
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/releases"

    headers = {"Accept": "application/vnd.github+json", "User-Agent": user_agent}

    try:
        res = requests.get(url, headers=headers, timeout=20)
    except requests.Timeout as exc:
        raise RuntimeError(
            "Network timeout while contacting GitHub. Try again."
        ) from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Network error while contacting GitHub: {exc}") from exc

    # Friendly HTTP errors
    if res.status_code == 404:
        raise RuntimeError(f"Repo not found: {owner}/{repo} (GitHub returned 404).")
    if res.status_code in (401, 403):
        hint = _rate_limit_hint(res)
        # 403 can be rate limit or forbidden; hint helps
        raise RuntimeError(
            f"GitHub rejected the request ({res.status_code}).{hint} "
            f"Tip: Try again later, or avoid --refresh to use cache."
        )
    if res.status_code == 429:
        hint = _rate_limit_hint(res)
        raise RuntimeError(
            f"Too many requests (429).{hint} Tip: wait a bit or rely on cache."
        )

    try:
        res.raise_for_status()
    except requests.HTTPError as exc:
        raise RuntimeError(
            f"GitHub API error {res.status_code}: {res.text[:200]}"
        ) from exc

    data = res.json()
    if not isinstance(data, list):
        raise RuntimeError("Unexpected GitHub response (expected a list of releases).")

    return data
