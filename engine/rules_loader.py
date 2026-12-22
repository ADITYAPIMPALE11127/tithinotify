"""
STEP 10c: rules.yaml loader.

Loads the canonical rule definitions and provides:
  - get_observance(key) -> dict
  - all_observances() -> dict[key, dict]
  - all_festivals() -> dict[key, dict]
  - validate_rules() -> raises on schema violations
  - dispatch table: maps observance key -> engine function
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import yaml

ROOT = Path(__file__).resolve().parent.parent
RULES_FILE = ROOT / "rules.yaml"

_REQUIRED = {
    "display_name", "marathi_name", "tithi", "paksha",
    "anchor", "occurrences", "confidence", "verified_against",
    "edge_rules",
}

_FESTIVAL_REQUIRED = {
    "display_name", "marathi_name", "base_observance",
    "lunar_month", "date_2027", "day_offset", "confidence",
    "convention_note",
}

_VALID_PAKSHA = {"shukla", "krishna", "both"}
_VALID_ANCHOR = {"sunrise", "sunset", "moonrise", "midnight"}
_VALID_CONFIDENCE = {"drik_panchang", "kalnirnay", "engine_self_consistent"}
_VALID_OCCURRENCES = {"monthly", "annual"}


def load_rules(path: Path = RULES_FILE) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_rules(rules: dict) -> None:
    if rules.get("version") != 1:
        raise ValueError(f"rules.yaml: unsupported version {rules.get('version')!r}")

    obs = rules.get("observances")
    if not isinstance(obs, dict) or not obs:
        raise ValueError("rules.yaml: 'observances' must be a non-empty mapping")

    for key, entry in obs.items():
        missing = _REQUIRED - entry.keys()
        if missing:
            raise ValueError(f"rules.yaml: observance '{key}' missing {sorted(missing)}")
        if not isinstance(entry["tithi"], int) or not 1 <= entry["tithi"] <= 30:
            raise ValueError(f"rules.yaml: '{key}' tithi must be int 1..30")
        if entry["paksha"] not in _VALID_PAKSHA:
            raise ValueError(f"rules.yaml: '{key}' bad paksha {entry['paksha']!r}")
        if entry["anchor"] not in _VALID_ANCHOR:
            raise ValueError(f"rules.yaml: '{key}' bad anchor {entry['anchor']!r}")
        if entry["confidence"] not in _VALID_CONFIDENCE:
            raise ValueError(f"rules.yaml: '{key}' bad confidence {entry['confidence']!r}")
        if entry["occurrences"] not in _VALID_OCCURRENCES:
            raise ValueError(f"rules.yaml: '{key}' bad occurrences {entry['occurrences']!r}")

    known_edges = set(rules.get("edge_rules", {}).keys())
    for key, entry in obs.items():
        for er in entry["edge_rules"]:
            if er not in known_edges:
                raise ValueError(
                    f"rules.yaml: observance '{key}' references unknown "
                    f"edge rule '{er}'"
                )

    # annual_festivals (optional but validated if present)
    fests = rules.get("annual_festivals", {})
    if fests:
        if not isinstance(fests, dict):
            raise ValueError("rules.yaml: 'annual_festivals' must be a mapping")
        obs_keys = set(obs.keys())
        for key, entry in fests.items():
            missing = _FESTIVAL_REQUIRED - entry.keys()
            if missing:
                raise ValueError(
                    f"rules.yaml: annual_festival '{key}' missing {sorted(missing)}"
                )
            if entry["base_observance"] not in obs_keys:
                raise ValueError(
                    f"rules.yaml: annual_festival '{key}' base_observance "
                    f"'{entry['base_observance']}' not in observances"
                )
            if entry["confidence"] not in _VALID_CONFIDENCE:
                raise ValueError(
                    f"rules.yaml: annual_festival '{key}' bad confidence"
                )


def all_observances(path: Path = RULES_FILE) -> dict:
    rules = load_rules(path)
    validate_rules(rules)
    return rules["observances"]


def all_festivals(path: Path = RULES_FILE) -> dict:
    rules = load_rules(path)
    validate_rules(rules)
    return rules.get("annual_festivals", {}) or {}


def get_observance(key: str, path: Path = RULES_FILE) -> dict:
    obs = all_observances(path)
    if key not in obs:
        raise KeyError(f"rules.yaml: unknown observance '{key}'")
    return obs[key]


def _dispatch_table() -> dict:
    from engine.observances import (
        find_sankashti, find_ekadashis,
        find_shivaratri, find_vinayaki, find_purnima, find_amavasya,
        find_shukla_pratipada, find_krishna_ashtami,
        find_shukla_chaturthi, find_shukla_chaturdashi, find_shukla_dashami,
    )

    def _ekadashi_shukla(year, month, lat, lon):
        return [r for r in find_ekadashis(year, month, lat, lon)
                if r.paksha == "Shukla"]

    def _ekadashi_krishna(year, month, lat, lon):
        return [r for r in find_ekadashis(year, month, lat, lon)
                if r.paksha == "Krishna"]

    return {
        "sankashti":             find_sankashti,
        "ekadashi_shukla":       _ekadashi_shukla,
        "ekadashi_krishna":      _ekadashi_krishna,
        "shivaratri":            find_shivaratri,
        "vinayaki":              find_vinayaki,
        "purnima":               find_purnima,
        "amavasya":              find_amavasya,
        "shukla_pratipada":      find_shukla_pratipada,
        "krishna_ashtami":       find_krishna_ashtami,
        "shukla_chaturthi":      find_shukla_chaturthi,
        "shukla_chaturdashi":    find_shukla_chaturdashi,
        "shukla_dashami":        find_shukla_dashami,
    }


def get_finder(key: str) -> Callable:
    table = _dispatch_table()
    if key not in table:
        raise KeyError(f"rules_loader: no finder for '{key}'")
    return table[key]