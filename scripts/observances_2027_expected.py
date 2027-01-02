"""
Single source of truth for expected 2027 Pune dates for:
  Shivaratri, Vinayaki, Purnima, Amavasya.

STEP 16c-1c: Shivaratri dates corrected to Drik-published list
(5 Jan, 4 Feb, 6 Mar, 5 Apr, 4 May, 3 Jun, 2 Jul, 31 Jul, 30 Aug,
28 Sep, 27 Oct, 26 Nov, 25 Dec) after fixing tithi 14->29 and anchor
midnight->midnight_end. All 13 dates now match Drik.

Vinayaki still uses tithi 19 (WRONG — known bug, STEP 16c-2 fix pending).
Purnima / Amavasya engine-self-consistent only.

Schema:
  SHIVARATRI_2027 = [iso, ...]
  VINAYAKI_2027   = [iso, ...]
  PURNIMA_2027    = [iso, ...]
  AMAVASYA_2027   = [iso, ...]
"""

# Monthly Shivaratri — Krishna Chaturdashi (tithi 29) at END-of-day midnight
# Drik-published 2027 dates (13 entries; Aug has two: 31 Jul + 30 Aug)
SHIVARATRI_2027 = [
    "2027-01-05",
    "2027-02-04",
    "2027-03-06",
    "2027-04-05",
    "2027-05-04",
    "2027-06-03",
    "2027-07-02",
    "2027-07-31",
    "2027-08-30",
    "2027-09-28",
    "2027-10-27",
    "2027-11-26",
    "2027-12-25",
]

# Monthly Vinayaki — CURRENTLY WRONG (tithi 19 = Sankashti Chaturthi).
# Known bug — STEP 16c-2 will fix to tithi 4 + midday anchor.
# Fixture kept as-is for now so validate still reflects current engine.
VINAYAKI_2027 = [
    "2027-01-11",
    "2027-02-10",
    "2027-03-12",
    "2027-04-10",
    "2027-05-09",
    "2027-06-08",
    "2027-07-07",
    "2027-08-05",
    "2027-09-04",
    "2027-10-03",
    "2027-11-02",
    "2027-12-01",
    "2027-12-31",
]
# Purnima — Shukla Purnima at sunrise (engine-self-consistent)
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

# Amavasya — Krishna Amavasya at sunrise (engine-self-consistent)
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