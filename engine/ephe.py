"""
Ephemeris path setup. Must be imported before any swisseph call that
needs Swiss Ephemeris files.

Falls back to Moshier if files are absent. STEP 2 tolerates Moshier;
STEP 4 (validation vs Drik) will require real files — see flag in turn.
"""
import os
import swisseph as swe

# Directory where sepl_18.se1 / semo_18.se1 etc. will live (added in STEP 4).
# For now, point at ./ephe if it exists, else leave default (Moshier fallback).
_EPHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ephe")

if os.path.isdir(_EPHE_DIR):
    swe.set_ephe_path(_EPHE_DIR)