"""STEP 9 smoke: rules.yaml loads + validates + dispatches to engine."""
from engine.rules_loader import all_observances, get_finder

if __name__ == "__main__":
    obs = all_observances()
    print(f"Loaded {len(obs)} observances from rules.yaml:")
    for key, entry in obs.items():
        print(f"  {key:<18} tithi={entry['tithi']:>2} "
              f"paksha={entry['paksha']:<8} anchor={entry['anchor']:<9} "
              f"confidence={entry['confidence']}")

    # Dispatch works for all
    for key in obs:
        fn = get_finder(key)
        print(f"  finder for {key}: {fn.__name__}")

    # Smoke call: Pune Jan 2027 Sankashti via rules dispatch
    finder = get_finder("sankashti")
    r = finder(2027, 1, 18.5204, 73.8567)
    print(f"Smoke Sankashti Pune 2027-01: {r.month_date} (rule={r.rule_applied})")
    assert r.month_date.isoformat() == "2027-01-25"

    print("SMOKE OK")