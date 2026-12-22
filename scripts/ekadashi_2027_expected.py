"""
Single source of truth for expected Ekadashi dates (Pune 2027), Smarta.

25 entries — 2027 has 25 Ekadashis (June has three: 1 Jun, 14 Jun, 30 Jun).
Dates follow Kalnirnay / Smarta convention (sunrise-anchored).

Schema:
  EKADASHI_2027 = [(iso_date, paksha, rule_note), ...]  # sorted by date

rule_note is one of:
  "unique"
  "two_qualifying_first_wins"
  "no_qualifying_day_keep_most_ekadashi"
"""

EKADASHI_2027 = [
    ("2027-01-03", "Krishna", "unique"),
    ("2027-01-19", "Shukla",  "unique"),
    ("2027-02-02", "Krishna", "unique"),
    ("2027-02-17", "Shukla",  "unique"),
    ("2027-03-03", "Krishna", "two_qualifying_first_wins"),
    ("2027-03-18", "Shukla",  "unique"),
    ("2027-04-02", "Krishna", "unique"),
    ("2027-04-17", "Shukla",  "unique"),
    ("2027-05-02", "Krishna", "unique"),
    ("2027-05-16", "Shukla",  "unique"),
    ("2027-06-01", "Krishna", "unique"),
    ("2027-06-14", "Shukla",  "unique"),
    ("2027-06-30", "Krishna", "unique"),
    ("2027-07-14", "Shukla",  "unique"),
    ("2027-07-29", "Krishna", "no_qualifying_day_keep_most_ekadashi"),
    ("2027-08-12", "Shukla",  "unique"),
    ("2027-08-28", "Krishna", "unique"),
    ("2027-09-11", "Shukla",  "unique"),
    ("2027-09-26", "Krishna", "unique"),
    ("2027-10-11", "Shukla",  "unique"),
    ("2027-10-25", "Krishna", "unique"),
    ("2027-11-10", "Shukla",  "unique"),
    ("2027-11-24", "Krishna", "unique"),
    ("2027-12-09", "Shukla",  "unique"),
    ("2027-12-23", "Krishna", "unique"),
]