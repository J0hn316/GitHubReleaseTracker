from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any


def load_cache(cache_file: Path, ttl_seconds: int) -> list[dict[str, Any]] | None:
    """
    Load cached data if it exists and is still fresh.
    Returns None if cache is missing or expired.
    """
    if not cache_file.exists():
        return None

    try:
        with open(cache_file, "r", encoding="utf-8") as file:
            payload = json.load(file)

        timestamp = payload.get("timestamp")
        data = payload.get("data")

        if not isinstance(timestamp, (int, float)):
            return None

        if not isinstance(data, list):
            return None

        age = time.time() - timestamp
        if age > ttl_seconds:
            return None

        return data
    except Exception:
        # Corrupt cache → ignore it safely
        return None


def save_cache(cache_file: Path, data: list[dict[str, Any]]) -> None:
    """
    Save data to cache with current timestamp.
    """
    cache_file.parent.mkdir(parents=True, exist_ok=True)

    payload = {"timestamp": time.time(), "data": data}

    with open(cache_file, "w", encoding="utf-8") as file:
        json.dump(payload, file)
