"""
STEP 13: compute which subscriptions need a push today/tomorrow.

Pure function: takes calendar dict + subscriptions + today's date +
SentLog lookup, returns a list of dispatch items.

Today's date is passed in (not read from clock) so the caller controls
it — the endpoint reads `date` from the request body (defaults to
today IST), tests pass a fixed date, Cloudflare Worker can pass the
date it already computed.
"""
from __future__ import annotations

import datetime as dt
from typing import Iterable

from .calendar_data import load_calendar
from .models import Subscription, SentLog


def _ist_today() -> dt.date:
    """Today's IST civil date."""
    return (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()


def _observance_dates_for_city(city_key: str) -> dict:
    """
    Return {observance_key: [date_str, ...]} for the city — flattened
    from calendar.json's observances AND festivals blocks.

    Both monthly observances and curated festivals are pushable targets
    — the scheduler doesn't care which layer they came from.
    """
    cal = load_calendar()
    city = cal["cities"].get(city_key)
    if city is None:
        return {}

    out: dict = {}

    # Monthly / base observances
    for key, entries in city["observances"].items():
        out[key] = [e["date"] for e in entries]

    # Curated festivals (keyed by festival key)
    for fest in city["festivals"]:
        fkey = fest["key"]
        out.setdefault(fkey, []).append(fest["date"])

    return out


def _is_observance_key_valid(key: str) -> bool:
    """Key must exist in calendar.json observance_meta OR festival_meta."""
    cal = load_calendar()
    return key in cal["observance_meta"] or key in cal["festival_meta"]


def compute_dispatch(today: dt.date | None = None) -> list[dict]:
    """
    For each enabled Subscription:
      - resolve its city (via Preference)
      - look up dates for its observance_key in that city
      - for each lead_day in (subscription.lead_days or preference.default_lead_days):
          target = today + lead_day
          if target in observance_dates: candidate
      - skip if SentLog(subscription, key, date, lead_day) already exists
      - else emit dispatch item

    Returns list of dicts:
      {
        "subscription_id": int,
        "user_email": str,
        "city_key": str,
        "observance_key": str,
        "occasion_date": "YYYY-MM-DD",
        "lead_day": int,
      }
    Sorted by (occasion_date, lead_day, subscription_id) for determinism.
    """
    if today is None:
        today = _ist_today()

    # Bulk-load subscriptions with preference+city to avoid N+1
    subs = (
        Subscription.objects
        .filter(enabled=True)
        .select_related("user", "user__preference", "user__preference__city")
        .order_by("id")
    )

    # Cache observance dates per city (don't reload per sub)
    city_dates_cache: dict[str, dict] = {}

    # Prefetch SentLogs for candidate (sub, date, lead) — one query per sub
    # is acceptable here; #subs is small (family launch). For scale, add
    # a single bulk query — flagged for STEP 22 (load test).
    items: list[dict] = []

    for sub in subs:
        try:
            pref = sub.user.preference
        except Exception:
            # User has no Preference row — can't resolve city. Skip.
            continue
        city_key = pref.city.key
        if city_key not in city_dates_cache:
            city_dates_cache[city_key] = _observance_dates_for_city(city_key)
        obs_dates = city_dates_cache[city_key]

        if sub.observance_key not in obs_dates:
            # Subscription references an observance not in this city's
            # calendar (e.g. misconfigured) — skip silently.
            continue

        lead_days = sub.lead_days if sub.lead_days else pref.default_lead_days
        if not lead_days:
            # No lead days configured — skip.
            continue

        dates_for_key = set(obs_dates[sub.observance_key])

        for ld in lead_days:
            target = today + dt.timedelta(days=ld)
            iso = target.isoformat()
            if iso not in dates_for_key:
                continue
            # Idempotency: skip if SentLog already records this push
            if SentLog.objects.filter(
                subscription=sub,
                occasion_key=sub.observance_key,
                occasion_date=target,
                lead_day=ld,
            ).exists():
                continue
            items.append({
                "subscription_id": sub.id,
                "user_email": sub.user.email,
                "city_key": city_key,
                "observance_key": sub.observance_key,
                "occasion_date": iso,
                "lead_day": ld,
            })

    items.sort(key=lambda x: (x["occasion_date"], x["lead_day"],
                              x["subscription_id"]))
    return items