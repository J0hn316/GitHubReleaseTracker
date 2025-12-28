# GitHub Releases Tracker

A Python CLI tool that fetches GitHub releases for a repository, caches results locally (TTL-based), and lets you search and filter releases — including release notes — from the terminal.

This project focuses on real-world backend tooling patterns: API clients, disk caching, structured models, clean CLI design, and maintainable architecture.

---

## Features

- Fetch GitHub releases for any `owner/repo`
- Local JSON cache with TTL (faster repeat runs, fewer API calls)
- `--refresh` flag to bypass cache
- Search releases by keyword across:
  - release name
  - tag
  - release notes body
- Filters:
  - `--since YYYY-MM-DD`
  - `--include-prerelease`
  - `--include-drafts`
- Output options:
  - `--limit`
  - `--show-body` with configurable snippet length
- Friendly error handling for:
  - rate limits
  - missing repos
  - network issues

---

## Project Structure

github-release-tracker/
├── src/
│ ├── `client.py # GitHub API calls + friendly error`
│ ├── `cache.py # TTL-based disk cache`
│ ├── `models.py # Release dataclass + parsing helpers`
│ ├── `formatters.py # Output formatting`
│ └── `fetcher.py # CLI orchestration`
├── cache/ # Cached API responses (ignored by git)
├── config.json # Defaults (repo, cache TTL, user-agent)
├── `README.md`
└── .gitignore

---

# Setup

### 1. Create and activate a virtual environment

**Windows (Git Bash / Bash in VS Code)**

```bash
python -m venv .venv
source .venv/Scripts/activate
```

### 2. Install dependencies

```bash
python -m pip install requests
```

# Usage

Run with the default repository (from config.json):

```bash
python src/fetcher.py
```

Specify a repository:

```bash
python src/fetcher.py --repo vitejs/vite
```

Search releases (name, tag, or body):

```bash
python src/fetcher.py --repo vitejs/vite --query security
```

Show a snippet of release notes:

```bash
python src/fetcher.py --repo vitejs/vite --query beta --show-body --body-chars 250
```

Filter by date:

```bash
python src/fetcher.py --repo python/cpython --since 2025-01-01
```

Include prereleases and drafts:

```bash
python src/fetcher.py --repo vitejs/vite --include-prerelease --include-drafts
```

Force refresh (ignore cache):

```bash
python src/fetcher.py --repo vitejs/vite --refresh
```
