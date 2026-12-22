"""
STEP 10c: generate data/calendar.json for 2027 from rules.yaml dispatch.

Byte-deterministic. Now emits:
  - cities.<city>.observances  (monthly vrats + base observances)
  - cities.<city>.festivals    (curated annual festivals, 2027 dates)
  - observance_meta            (global meta for observances)
  - festival_meta              (global meta for festivals)

Usage:
    python -m scripts.gen_calendar
    python -m scripts.gen_calendar --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from engine.rules_loader import all_observances, all_festivals, get_finder

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_FILE = DATA_DIR / "calendar.json"
CITIES_FILE = ROOT / "fixtures" / "cities.yaml"

YEAR = 2027
TIMEZONE = "Asia/Kolkata"


def load_cities() -> dict:
    with open(CITIES_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)["cities"]


def _result_date(r) -> str:
    d = r.month_date if hasattr(r, "month_date") else r
    return d.isoformat()


def _result_rule(r) -> str:
    return getattr(r, "rule_applied", "UNIQUE_QUALIFYING_DAY")


def collect_for_city(city: dict, observance_keys: list, festivals: dict) -> tuple:
    lat, lon = city["lat"], city["lon"]
    observances_out = {}

    for key in observance_keys:
        finder = get_finder(key)
        entries = []
        for month in range(1, 13):
            result = finder(YEAR, month, lat, lon)
            if isinstance(result, list):
                for r in result:
                    entries.append({
                        "date": _result_date(r),
                        "rule": _result_rule(r),
                    })
            else:
                entries.append({
                    "date": _result_date(result),
                    "rule": _result_rule(result),
                })
        seen = set()
        deduped = []
        for e in entries:
            k = (e["date"], e["rule"])
            if k in seen:
                continue
            seen.add(k)
            deduped.append(e)
        deduped.sort(key=lambda e: e["date"])
        observances_out[key] = deduped

    # Curated festivals: pinned 2027 dates (city-independent for v1)
    festivals_out = []
    for fkey, entry in festivals.items():
        festivals_out.append({
            "key": fkey,
            "date": entry["date_2027"],
            "base_observance": entry["base_observance"],
            "day_offset": entry["day_offset"],
        })
    festivals_out.sort(key=lambda e: e["date"])

    return observances_out, festivals_out


def build_calendar() -> dict:
    rules_obs = all_observances()
    rules_fests = all_festivals()
    observance_keys = list(rules_obs.keys())
    cities = load_cities()

    cities_out = {}
    for city_key, city in cities.items():
        obs_out, fests_out = collect_for_city(city, observance_keys, rules_fests)
        cities_out[city_key] = {
            "name": city["name"],
            "lat": city["lat"],
            "lon": city["lon"],
            "observances": obs_out,
            "festivals": fests_out,
        }

    observance_meta = {}
    for key, entry in rules_obs.items():
        observance_meta[key] = {
            "display_name": entry["display_name"],
            "marathi_name": entry["marathi_name"],
            "tithi": entry["tithi"],
            "paksha": entry["paksha"],
            "anchor": entry["anchor"],
            "confidence": entry["confidence"],
            "verified_against": entry["verified_against"],
        }

    festival_meta = {}
    for key, entry in rules_fests.items():
        festival_meta[key] = {
            "display_name": entry["display_name"],
            "marathi_name": entry["marathi_name"],
            "base_observance": entry["base_observance"],
            "lunar_month": entry["lunar_month"],
            "confidence": entry["confidence"],
            "convention_note": entry["convention_note"],
        }

    return {
        "schema_version": 1,
        "year": YEAR,
        "timezone": TIMEZONE,
        "cities": cities_out,
        "observance_meta": observance_meta,
        "festival_meta": festival_meta,
    }


def render(calendar: dict) -> str:
    return json.dumps(calendar, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate calendar.json.")
    ap.add_argument("--check", action="store_true",
                    help="Dry-run: exit 0 if calendar.json is up to date.")
    args = ap.parse_args()

    calendar = build_calendar()
    content = render(calendar)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if OUT_FILE.exists() and OUT_FILE.read_text(encoding="utf-8") == content:
        if args.check:
            print("calendar.json up to date.")
            return 0
        print("calendar.json already up to date (no writes).")
        return 0

    if args.check:
        print("calendar.json would change (regenerate).")
        return 1

    OUT_FILE.write_text(content, encoding="utf-8")
    n_cities = len(calendar["cities"])
    total_obs = sum(
        len(entries)
        for city in calendar["cities"].values()
        for entries in city["observances"].values()
    )
    total_fests = sum(
        len(city["festivals"])
        for city in calendar["cities"].values()
    )
    print(f"Wrote {OUT_FILE.relative_to(ROOT)}")
    print(f"  cities: {n_cities}")
    print(f"  observances per city: {len(calendar['observance_meta'])}")
    print(f"  total observance entries: {total_obs}")
    print(f"  annual festivals per city: {len(calendar['festival_meta'])}")
    print(f"  total festival entries: {total_fests}")
    return 0


if __name__ == "__main__":
    sys.exit(main())