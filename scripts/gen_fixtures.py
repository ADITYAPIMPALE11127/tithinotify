"""
Generate fixture CSVs for every city in fixtures/cities.yaml.

Usage:
    python -m scripts.gen_fixtures          # write all CSVs
    python -m scripts.gen_fixtures --check  # dry-run

Writes (per city):
    fixtures/sankashti_<city>_2027.csv
    fixtures/ekadashi_<city>_2027.csv
    fixtures/shivaratri_<city>_2027.csv
    fixtures/vinayaki_<city>_2027.csv
    fixtures/purnima_<city>_2027.csv
    fixtures/amavasya_<city>_2027.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from scripts import sankashti_2027_expected as sank_expected
from scripts import ekadashi_2027_expected as ek_expected
from scripts import observances_2027_expected as ob_expected

ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = ROOT / "fixtures"
CITIES_FILE = FIXTURES_DIR / "cities.yaml"


def load_cities() -> dict:
    with open(CITIES_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)["cities"]


def sankashti_rows(city_key: str) -> list:
    overrides = sank_expected.CITY_OVERRIDES.get(city_key, {})
    rows = []
    for month in range(1, 13):
        iso, note = overrides.get(month, sank_expected.DEFAULT_2027[month])
        rows.append((month, iso, note))
    return rows


def render_sankashti(rows: list) -> str:
    lines = ["month,expected_date,rule_note"]
    for month, iso, note in rows:
        lines.append(f"{month},{iso},{note}")
    return "\n".join(lines) + "\n"


def render_ekadashi() -> str:
    lines = ["expected_date,paksha,rule_note"]
    for iso, paksha, note in ek_expected.EKADASHI_2027:
        lines.append(f"{iso},{paksha},{note}")
    return "\n".join(lines) + "\n"


def render_simple(date_list: list) -> str:
    lines = ["expected_date"]
    for iso in date_list:
        lines.append(iso)
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate fixture CSVs.")
    ap.add_argument("--check", action="store_true",
                    help="Dry-run: report files that would change.")
    args = ap.parse_args()

    cities = load_cities()
    outputs = {}

    for city_key in cities:
        outputs[f"sankashti_{city_key}_2027.csv"] = render_sankashti(
            sankashti_rows(city_key)
        )
        outputs[f"ekadashi_{city_key}_2027.csv"] = render_ekadashi()
        outputs[f"shivaratri_{city_key}_2027.csv"] = render_simple(
            ob_expected.SHIVARATRI_2027
        )
        outputs[f"vinayaki_{city_key}_2027.csv"] = render_simple(
            ob_expected.VINAYAKI_2027
        )
        outputs[f"purnima_{city_key}_2027.csv"] = render_simple(
            ob_expected.PURNIMA_2027
        )
        outputs[f"amavasya_{city_key}_2027.csv"] = render_simple(
            ob_expected.AMAVASYA_2027
        )

    changed, written = [], []
    for name, content in outputs.items():
        path = FIXTURES_DIR / name
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        changed.append(name)
        if not args.check:
            path.write_text(content, encoding="utf-8")
            written.append(name)

    if args.check:
        if changed:
            print("Would change:")
            for n in changed:
                print("  " + n)
            return 1
        print("All fixtures up to date.")
        return 0

    print("Wrote:" if written else "All fixtures already up to date.")
    for n in written:
        print("  " + n)
    return 0


if __name__ == "__main__":
    sys.exit(main())