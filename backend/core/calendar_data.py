"""
Loads data/calendar.json once and caches it in memory.

The file is generated offline by scripts/gen_calendar.py and committed
to the repo. Backend never computes calendars — it only serves this.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings


@lru_cache(maxsize=1)
def load_calendar() -> dict:
    path: Path = settings.CALENDAR_JSON_PATH
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def clear_cache() -> None:
    """Call after regenerating calendar.json (e.g. in tests)."""
    load_calendar.cache_clear()