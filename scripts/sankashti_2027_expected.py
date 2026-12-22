"""
Single source of truth for expected Sankashti dates (2027).

Generator input. NOT fixture data — lives under scripts/ so fixtures/
stays pure data.

Schema:
  DEFAULT_2027[month] = (expected_date_iso, rule_note)
  CITY_OVERRIDES[city_key] = { month: (iso, rule_note) }
                             ^ only months that deviate from DEFAULT.

rule_note values must match engine/validate.py's EXPECTED_RULE keys.
"""

DEFAULT_2027 = {
    1:  ("2027-01-25", "unique"),
    2:  ("2027-02-24", "no_qualifying_day_keep_most_chaturthi"),
    3:  ("2027-03-25", "unique"),
    4:  ("2027-04-24", "unique"),
    5:  ("2027-05-23", "two_qualifying_first_wins"),
    6:  ("2027-06-22", "unique"),
    7:  ("2027-07-22", "unique"),
    8:  ("2027-08-20", "unique"),
    9:  ("2027-09-19", "unique"),
    10: ("2027-10-18", "unique"),
    11: ("2027-11-17", "unique"),
    12: ("2027-12-16", "unique"),
}

# Per-city overrides. Empty right now: STEP 6 confirmed all four cities
# share identical 2027 Sankashti dates. Add e.g.
#   {"delhi": {2: ("2027-02-25", "no_qualifying_day_keep_most_chaturthi")}}
# if a future city/year genuinely differs.
CITY_OVERRIDES: dict = {}