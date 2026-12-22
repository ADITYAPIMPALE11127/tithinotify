"""
Validate engine observances against Drik/Kalnirnay fixtures
for all four cities (2027). Also cross-checks rules.yaml dispatch
and curated festival pinning.
"""
import csv
import datetime as dt
from pathlib import Path

import yaml

from engine.observances import (
    find_sankashti, find_ekadashis,
    find_shivaratri, find_vinayaki, find_purnima, find_amavasya,
)
from engine.rules_loader import all_observances, all_festivals, get_finder

ROOT = Path(__file__).resolve().parent.parent
CITIES_FILE = ROOT / "fixtures" / "cities.yaml"
FIXTURE_DIR = ROOT / "fixtures"

EXPECTED_RULE = {
    "unique": "UNIQUE_QUALIFYING_DAY",
    "no_qualifying_day_keep_most_chaturthi": "OBSERVE_ON_CHATURTHI_END",
    "two_qualifying_first_wins": "FIRST_QUALIFYING_DAY_WINS",
    "no_qualifying_day_keep_most_ekadashi": "OBSERVE_ON_EKADASHI_END",
}


def load_cities():
    with open(CITIES_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)["cities"]


def load_sankashti(city_key):
    path = FIXTURE_DIR / f"sankashti_{city_key}_2027.csv"
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "month": int(r["month"]),
                "expected_date": dt.date.fromisoformat(r["expected_date"]),
                "rule_note": r["rule_note"],
            })
    return rows


def load_ekadashi(city_key):
    path = FIXTURE_DIR / f"ekadashi_{city_key}_2027.csv"
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "expected_date": dt.date.fromisoformat(r["expected_date"]),
                "paksha": r["paksha"],
                "rule_note": r["rule_note"],
            })
    return rows


def load_simple_dates(city_key, kind):
    path = FIXTURE_DIR / f"{kind}_{city_key}_2027.csv"
    dates = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            dates.append(dt.date.fromisoformat(r["expected_date"]))
    return dates


def _compare_dates(engine_dates, fixture_dates):
    if len(engine_dates) != len(fixture_dates):
        print(f"  LENGTH MISMATCH: engine={len(engine_dates)} "
              f"fixture={len(fixture_dates)}")
    n = min(len(engine_dates), len(fixture_dates))
    mismatches = []
    for i in range(n):
        e, f = engine_dates[i], fixture_dates[i]
        ok = (e == f)
        print(f"  {e.isoformat():<12}{f.isoformat():<12}"
              f"{'OK' if ok else 'MISMATCH'}")
        if not ok:
            mismatches.append((i + 1, e, f))
    print(f"  Date mismatches: {len(mismatches)}")
    for i, e, f in mismatches:
        print(f"    entry {i}: engine={e} fixture={f}")
    return mismatches


def validate_city(city_key, city):
    lat, lon = city["lat"], city["lon"]
    print(f"\n=== {city['name']} ({lat}, {lon}) ===")

    # Sankashti
    sank_mm, sank_rm = [], []
    print("Sankashti:")
    print(f"{'Month':<6}{'Engine':<12}{'Drik':<12}{'Rule':<32}{'Status'}")
    print("-" * 78)
    for fx in load_sankashti(city_key):
        r = find_sankashti(2027, fx["month"], lat, lon)
        ok = r.month_date == fx["expected_date"]
        print(f"{fx['month']:<6}{r.month_date.isoformat():<12}"
              f"{fx['expected_date'].isoformat():<12}"
              f"{r.rule_applied:<32}{'OK' if ok else 'MISMATCH'}")
        if not ok:
            sank_mm.append((fx["month"], r.month_date, fx["expected_date"]))
        if r.rule_applied != EXPECTED_RULE[fx["rule_note"]]:
            sank_rm.append((fx["month"], r.rule_applied,
                            EXPECTED_RULE[fx["rule_note"]]))
    print(f"Date mismatches: {len(sank_mm)}  Rule mismatches: {len(sank_rm)}")

    # Ekadashi
    ek_dm, ek_rm = [], []
    print("Ekadashi:")
    print(f"{'Engine':<12}{'Drik':<12}{'Paksha':<9}{'Rule':<32}{'Status'}")
    print("-" * 82)
    fixtures = load_ekadashi(city_key)
    eng = []
    for m in range(1, 13):
        eng.extend(find_ekadashis(2027, m, lat, lon))
    eng.sort(key=lambda x: x.month_date)
    if len(eng) != len(fixtures):
        print(f"  LENGTH MISMATCH: engine={len(eng)} drik={len(fixtures)}")
    n = min(len(eng), len(fixtures))
    for i in range(n):
        r = eng[i]; fx = fixtures[i]
        ok = r.month_date == fx["expected_date"]
        print(f"{r.month_date.isoformat():<12}"
              f"{fx['expected_date'].isoformat():<12}"
              f"{fx['paksha']:<9}"
              f"{r.rule_applied:<32}{'OK' if ok else 'MISMATCH'}")
        if not ok:
            ek_dm.append((i + 1, r.month_date, fx["expected_date"]))
        if r.rule_applied != EXPECTED_RULE[fx["rule_note"]]:
            ek_rm.append((i + 1, r.rule_applied,
                          EXPECTED_RULE[fx["rule_note"]]))
    print(f"Date mismatches: {len(ek_dm)}  Rule mismatches: {len(ek_rm)}")

    # Simple observances
    simple = {}
    for kind, finder in (
        ("shivaratri", find_shivaratri),
        ("vinayaki",   find_vinayaki),
        ("purnima",    find_purnima),
        ("amavasya",   find_amavasya),
    ):
        print(f"{kind.capitalize()}:")
        eng = []
        for m in range(1, 13):
            eng.extend(finder(2027, m, lat, lon))
        eng.sort(key=lambda x: x.month_date)
        simple[kind] = _compare_dates(
            [r.month_date for r in eng],
            load_simple_dates(city_key, kind),
        )

    return (sank_mm, sank_rm, ek_dm, ek_rm,
            simple["shivaratri"], simple["vinayaki"],
            simple["purnima"], simple["amavasya"])


def validate_rules_yaml():
    print("\n" + "=" * 78)
    print("rules.yaml cross-check:")
    obs = all_observances()
    ok = True
    for key in obs:
        try:
            get_finder(key)
            print(f"  {key:<22} finder OK")
        except KeyError as e:
            print(f"  {key:<22} MISSING FINDER: {e}")
            ok = False

    fests = all_festivals()
    print("annual_festivals cross-check:")
    for key, entry in fests.items():
        if entry["base_observance"] not in obs:
            print(f"  {key:<22} BASE MISSING: {entry['base_observance']}")
            ok = False
        else:
            print(f"  {key:<22} base={entry['base_observance']} date={entry['date_2027']} OK")

    print("  rules.yaml OK" if ok else "  rules.yaml FAILED")
    return ok


def main():
    cities = load_cities()
    totals = [0] * 8
    for key, city in cities.items():
        res = validate_city(key, city)
        for i in range(8):
            totals[i] += len(res[i])

    print("\n" + "=" * 78)
    print(f"TOTAL Sankashti date mismatches: {totals[0]}")
    print(f"TOTAL Sankashti rule mismatches: {totals[1]}")
    print(f"TOTAL Ekadashi  date mismatches: {totals[2]}")
    print(f"TOTAL Ekadashi  rule mismatches: {totals[3]}")
    print(f"TOTAL Shivaratri date mismatches: {totals[4]}")
    print(f"TOTAL Vinayaki   date mismatches: {totals[5]}")
    print(f"TOTAL Purnima    date mismatches: {totals[6]}")
    print(f"TOTAL Amavasya   date mismatches: {totals[7]}")

    rules_ok = validate_rules_yaml()

    if all(t == 0 for t in totals) and rules_ok:
        print("VALIDATE OK")
    else:
        print("VALIDATE FAILED")


if __name__ == "__main__":
    main()