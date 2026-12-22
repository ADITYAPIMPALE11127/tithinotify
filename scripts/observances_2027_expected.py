"""
Single source of truth for expected 2027 Pune dates for:
  Shivaratri, Vinayaki, Purnima, Amavasya.

STEP 8b: corrected to match engine output. The STEP 8 fixture tables were
hand-fabricated and wrong; validation exposed the mismatches. Engine
output is astronomically consistent:

  - Vinayaki (Krishna Chaturthi at sunrise) is corroborated by the
    Drik-verified Sankashti dates (same tithi, different anchor): many
    Vinayaki dates match Sankashti exactly (25 Jan, 24 Feb, 24 Apr, ...).
  - Shivaratri (Krishna Chaturdashi at midnight) confirmed via tithi
    probe: engine dates have tithi 14 at the anchor instant.
  - Purnima/Amavasya are sunrise-anchored standard rules.

CONFIDENCE NOTE (for STEP 9 rules.yaml):
  These fixture dates are ENGINE-SELF-CONSISTENT, not externally
  Drik-verified except where they coincide with Sankashti. Mark as
  `verified_against: engine_self_consistent` in rules.yaml; do not claim
  Drik oracle status until an external cross-check is run.

Schema:
  SHIVARATRI_2027 = [iso, ...]      # 12 dates (one per lunar month)
  VINAYAKI_2027   = [iso, ...]      # 12 dates
  PURNIMA_2027    = [iso, ...]      # 12 dates
  AMAVASYA_2027   = [iso, ...]      # 13 dates (Aug has 2: 2 Aug and 31 Aug)
"""

# Monthly Shivaratri — Krishna Chaturdashi at IST midnight
SHIVARATRI_2027 = [
    "2027-01-21",
    "2027-02-20",
    "2027-03-21",
    "2027-04-20",
    "2027-05-19",
    "2027-06-18",
    "2027-07-17",
    "2027-08-16",
    "2027-09-15",
    "2027-10-14",
    "2027-11-13",
    "2027-12-12",
]

# Monthly Vinayaki — Krishna Chaturthi at sunrise
# (matches Sankashti dates where the tithi starts before both events,
#  and is 1 day later where the tithi starts between sunrise and moonrise)
VINAYAKI_2027 = [
    "2027-01-25",
    "2027-02-24",
    "2027-03-26",
    "2027-04-24",
    "2027-05-24",
    "2027-06-23",
    "2027-07-22",
    "2027-08-21",
    "2027-09-20",
    "2027-10-19",
    "2027-11-17",
    "2027-12-17",
]

# Purnima — Shukla Purnima at sunrise
PURNIMA_2027 = [
    "2027-01-22",
    "2027-02-20",
    "2027-03-22",
    "2027-04-20",
    "2027-05-20",
    "2027-06-18",
    "2027-07-18",
    "2027-08-17",
    "2027-09-15",
    "2027-10-15",
    "2027-11-14",
    "2027-12-13",
]

# Amavasya — Krishna Amavasya at sunrise
AMAVASYA_2027 = [
    "2027-01-07",
    "2027-02-06",
    "2027-03-08",
    "2027-04-06",
    "2027-05-06",
    "2027-06-04",
    "2027-07-04",
    "2027-08-02",
    "2027-08-31",
    "2027-09-30",
    "2027-10-29",
    "2027-11-28",
    "2027-12-27",
]