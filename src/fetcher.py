from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone


from models import Release
from client import fetch_releases
from formatters import format_releases
from cache import load_cache, save_cache


# Project root (one level above src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

CONFIG_PATH = PROJECT_ROOT / "config.json"
CACHE_DIR = PROJECT_ROOT / "cache"


def parse_repo(repo_str: str) -> tuple[str, str]:
    if "/" not in repo_str:
        raise argparse.ArgumentTypeError(
            "Repo must look like owner/name (e.g., python/cpython)"
        )

    owner, repo = repo_str.split("/", 1)

    if not owner or not repo:
        raise argparse.ArgumentTypeError(
            "Repo must look like owner/name (e.g., python/cpython)"
        )
    return owner, repo


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def build_parser(config: dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="GitHub Releases Tracker")

    specs = [
        dict(
            flags=["--repo"],
            kwargs=dict(
                type=parse_repo,
                default=parse_repo(config["default_repo"]),
                help="Repository in owner/name format",
            ),
        ),
        dict(
            flags=["--refresh"],
            kwargs=dict(
                action="store_true",
                help="Ignore cache and fetch fresh data",
            ),
        ),
        dict(
            flags=["--query"],
            kwargs=dict(
                type=str,
                default="",
                help="Filter releases by keyword (name or tag, case-insensitive)",
            ),
        ),
        dict(
            flags=["--limit"],
            kwargs=dict(
                type=int,
                default=5,
                help="Max number of releases to display",
            ),
        ),
        dict(
            flags=["--show-body"],
            kwargs=dict(
                action="store_true",
                help="Show a snippet of release notes in output",
            ),
        ),
        dict(
            flags=["--body-chars"],
            kwargs=dict(
                type=int,
                default=180,
                help="Max characters of body snippet when --show-body is used (default: 180)",
            ),
        ),
        dict(
            flags=["--include-prerelease"],
            kwargs=dict(
                action="store_true",
                help="Include prerelease releases (default: excluded)",
            ),
        ),
        dict(
            flags=["--include-drafts"],
            kwargs=dict(
                action="store_true",
                help="Include draft releases (default: excluded)",
            ),
        ),
        dict(
            flags=["--since"],
            kwargs=dict(
                type=str,
                default="",
                help="Only include releases published on/after this date (YYYY-MM-DD)",
            ),
        ),
    ]

    for spec in specs:
        parser.add_argument(*spec["flags"], **spec["kwargs"])

    return parser


def get_releases_raw(owner: str, repo: str, config: dict, refresh: bool) -> list[dict]:
    cache_file = CACHE_DIR / f"{owner}_{repo}.json"

    releases_raw = None

    if not refresh:
        releases_raw = load_cache(
            cache_file, ttl_seconds=int(config["cache_ttl_seconds"])
        )

    if releases_raw is None:
        releases_raw = fetch_releases(owner, repo, user_agent=config["user_agent"])
        save_cache(cache_file, releases_raw)

    return releases_raw


def to_models(releases_raw: list[dict]) -> list[Release]:
    return [Release.from_api(r) for r in releases_raw]


def parse_since_date(value: str) -> datetime | None:
    s = value.strip()
    if not s:
        return None
    try:
        # Interpreting as midnight UTC on that date
        return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise ValueError(
            "Invalid --since date. Use format YYYY-MM-DD (e.g., 2025-01-01)."
        )


def filter_releases(
    releases: list[Release],
    query: str,
    include_prerelease: bool,
    include_drafts: bool,
    since: str,
) -> list[Release]:
    q = query.strip().lower()
    since_dt = parse_since_date(since)
    filtered: list[Release] = []

    for r in releases:
        # drafts/prerelease filters
        if r.prerelease and not include_prerelease:
            continue
        if r.draft and not include_drafts:
            continue

        # since filter
        if since_dt is not None:
            if r.published_at is None:
                continue
            if r.published_at < since_dt:
                continue

        # query filter (name/tag/body)
        if q:
            if (
                q not in r.name.lower()
                and q not in r.tag.lower()
                and q not in r.body.lower()
            ):
                continue

        filtered.append(r)

    return filtered


def main() -> None:
    config = load_config()
    parser = build_parser(config)
    args = parser.parse_args()

    owner, repo = args.repo

    try:
        raw = get_releases_raw(owner, repo, config, refresh=args.refresh)
    except RuntimeError as exc:
        print(f"Error: {exc}")
        return
    except ValueError as exc:
        # for bad --since date format
        print(f"Error: {exc}")
        return

    models = to_models(raw)
    filtered = filter_releases(
        models,
        query=args.query,
        include_prerelease=args.include_prerelease,
        include_drafts=args.include_drafts,
        since=args.since,
    )

    if not filtered:
        if args.query.strip():
            print(f'No releases matched query: "{args.query}"')
        else:
            print("No releases found.")
        return

    output = format_releases(
        filtered,
        limit=args.limit,
        show_body=args.show_body,
        body_chars=args.body_chars,
    )
    print(output, end="")


if __name__ == "__main__":
    main()
