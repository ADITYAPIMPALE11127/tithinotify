"""
Rule-based observances. STEP 16c-2: Vinayaki fix — tithi 4 (Shukla
Chaturthi), midday anchor. Adds a `midday_on_ist_date` helper.

Also keeps the STEP 16c-1 Shivaratri fix (tithi 29, midnight_end).
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Optional

import swisseph as swe

from engine.swisseph_wrap import (
    jd_utc, sunrise as _sunrise_next, sunset as _sunset_next,
    moonrise as _moonrise_next, tithi_number, tithi_end,
)

IST_OFFSET_HOURS = 5.5
MIDDAY_HOUR = 12.0   # 12:00 IST as the midday anchor

SHUKLA_PRATIPADA = 1
SHUKLA_CHATURTHI = 4
SHUKLA_DASHAMI = 10
SHUKLA_EKADASHI = 11
SHUKLA_TRAYODASHI = 13
SHUKLA_CHATURDASHI = 14
PURNIMA = 15
KRISHNA_CHATURTHI = 19
KRISHNA_ASHTAMI = 23
KRISHNA_EKADASHI = 26
KRISHNA_TRAYODASHI = 28
SHIVARATRI = 29
AMAVASYA = 30

EKADASHI_TITHIS = (SHUKLA_EKADASHI, KRISHNA_EKADASHI)


# ---------- date helpers ----------

def civil_date_to_jd_ist_midnight(date: dt.date) -> float:
    return jd_utc(date.year, date.month, date.day, -IST_OFFSET_HOURS)


def civil_date_to_jd_ist_hour(date: dt.date, hour: float) -> float:
    """JD UT for a given IST civil date + hour of day (0..24)."""
    return jd_utc(date.year, date.month, date.day, hour - IST_OFFSET_HOURS)


def jd_to_ist_date(jd_ut: float) -> dt.date:
    y, m, d, h = swe.revjul(jd_ut)
    ut_dt = dt.datetime(y, m, d) + dt.timedelta(hours=h)
    return (ut_dt + dt.timedelta(hours=IST_OFFSET_HOURS)).date()


# ---------- anchor events on IST civil day ----------

def _event_on_ist_date(date: dt.date, lat: float, lon: float,
                       body_fn) -> Optional[float]:
    day_start = civil_date_to_jd_ist_midnight(date)
    day_end = day_start + 1.0
    try:
        t = body_fn(day_start, lat, lon)
    except RuntimeError:
        return None
    return t if t < day_end else None


def sunrise_on_ist_date(date, lat, lon) -> Optional[float]:
    return _event_on_ist_date(date, lat, lon, _sunrise_next)


def sunset_on_ist_date(date, lat, lon) -> Optional[float]:
    return _event_on_ist_date(date, lat, lon, _sunset_next)


def moonrise_on_ist_date(date, lat, lon) -> Optional[float]:
    return _event_on_ist_date(date, lat, lon, _moonrise_next)


def midnight_on_ist_date(date: dt.date) -> float:
    """Midnight at the START of civil day `date` (00:00 IST of date)."""
    return civil_date_to_jd_ist_midnight(date)


def midnight_end_of_ist_date(date: dt.date) -> float:
    """Midnight at the END of civil day `date` (00:00 IST of date+1).
    Used as Shivaratri anchor."""
    return civil_date_to_jd_ist_midnight(date + dt.timedelta(days=1))


def midday_on_ist_date(date: dt.date) -> float:
    """12:00 IST of civil day `date`. Used as Vinayaki anchor."""
    return civil_date_to_jd_ist_hour(date, MIDDAY_HOUR)


# ---------- tithi window helpers ----------

def tithi_start(jd_in_tithi: float, target_tithi: int) -> float:
    step = 1.0 / 24.0
    if tithi_number(jd_in_tithi) != target_tithi:
        raise RuntimeError(
            f"tithi_start: jd {jd_in_tithi} not in tithi {target_tithi} "
            f"(actual={tithi_number(jd_in_tithi)})"
        )
    t = jd_in_tithi
    for _ in range(60):
        t -= step
        if tithi_number(t) != target_tithi:
            break
    else:
        raise RuntimeError("tithi_start: walked back 60h without leaving tithi")
    lo, hi = t, t + step
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if tithi_number(mid) == target_tithi:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def tithi_window(jd_in_tithi: float, target_tithi: int) -> tuple:
    return tithi_start(jd_in_tithi, target_tithi), tithi_end(jd_in_tithi)


def chaturthi_start(jd_in_chaturthi: float) -> float:
    return tithi_start(jd_in_chaturthi, KRISHNA_CHATURTHI)


def chaturthi_window(jd_in_chaturthi: float) -> tuple:
    return tithi_window(jd_in_chaturthi, KRISHNA_CHATURTHI)


# ---------- month scan + overlap ----------

def _days_in_month(year: int, month: int) -> list:
    first = dt.date(year, month, 1)
    nxt = dt.date(year + 1, 1, 1) if month == 12 else dt.date(year, month + 1, 1)
    days, d = [], first
    while d < nxt:
        days.append(d)
        d += dt.timedelta(days=1)
    return days


def _overlap_hours(day_start: float, day_end: float,
                   win_start: float, win_end: float) -> float:
    lo = max(day_start, win_start)
    hi = min(day_end, win_end)
    return max(0.0, (hi - lo) * 24.0)


def _find_tithi_window_near_month(days: list, target_tithi: int) -> Optional[tuple]:
    for d in days:
        day_start = civil_date_to_jd_ist_midnight(d)
        for h in range(0, 24, 2):
            jd = day_start + h / 24.0
            if tithi_number(jd) == target_tithi:
                return tithi_window(jd, target_tithi)
    return None


def _max_overlap_fallback(days: list, lat: float, lon: float,
                          target_tithi: int, anchor_fn) -> Optional[tuple]:
    win = _find_tithi_window_near_month(days, target_tithi)
    if win is None:
        return None
    win_start, win_end = win
    best = (None, None, -1)
    best_overlap = -1.0
    for d in days:
        day_start = civil_date_to_jd_ist_midnight(d)
        ov = _overlap_hours(day_start, day_start + 1.0, win_start, win_end)
        if ov > best_overlap:
            best_overlap = ov
            a = anchor_fn(d)
            best = (d, a, tithi_number(a) if a is not None else -1)
    return best


def _scan_occurrences(days: list, target_tithi: int, anchor_fn) -> list:
    occurrences = []
    run = []

    def flush():
        if run:
            d0, a0, t0 = run[0]
            rule = "UNIQUE_QUALIFYING_DAY" if len(run) == 1 else "FIRST_QUALIFYING_DAY_WINS"
            occurrences.append((d0, a0, t0, rule, [x[0] for x in run]))
            run.clear()

    for d in days:
        a = anchor_fn(d)
        t = tithi_number(a) if a is not None else None
        if t == target_tithi:
            run.append((d, a, t))
        else:
            flush()
    flush()
    return occurrences


# ---------- result types ----------

@dataclass
class SankashtiResult:
    month_date: dt.date
    tithi_at_moonrise: int
    moonrise_jd: Optional[float]
    rule_applied: str
    qualifying_days: list


@dataclass
class EkadashiResult:
    month_date: dt.date
    paksha: str
    tithi_at_sunrise: int
    sunrise_jd: Optional[float]
    rule_applied: str
    qualifying_days: list


@dataclass
class ObservanceResult:
    month_date: dt.date
    tithi_at_anchor: int
    anchor_jd: Optional[float]
    rule_applied: str
    qualifying_days: list


# ---------- Sankashti ----------

def find_sankashti(year: int, month: int, lat: float, lon: float) -> SankashtiResult:
    days = _days_in_month(year, month)
    candidates = []
    for d in days:
        mr = moonrise_on_ist_date(d, lat, lon)
        if mr is None:
            continue
        candidates.append((d, mr, tithi_number(mr)))

    qualifying = [(d, mr, t) for (d, mr, t) in candidates if t == KRISHNA_CHATURTHI]

    if len(qualifying) == 1:
        d, mr, t = qualifying[0]
        return SankashtiResult(d, t, mr, "UNIQUE_QUALIFYING_DAY",
                               [x[0] for x in qualifying])
    if len(qualifying) >= 2:
        d, mr, t = qualifying[0]
        return SankashtiResult(d, t, mr, "FIRST_QUALIFYING_DAY_WINS",
                               [x[0] for x in qualifying])

    best = _max_overlap_fallback(days, lat, lon, KRISHNA_CHATURTHI,
                                 lambda dd: moonrise_on_ist_date(dd, lat, lon))
    if best[0] is None:
        raise RuntimeError(
            f"find_sankashti: no Krishna Chaturthi window in {year}-{month:02d}"
        )
    return SankashtiResult(best[0], best[2], best[1], "OBSERVE_ON_CHATURTHI_END", [])


# ---------- Ekadashi ----------

def _ekadashi_fallback(days, lat, lon, target_tithi):
    win = _find_tithi_window_near_month(days, target_tithi)
    if win is None:
        return None
    win_start, win_end = win
    best_day = best_sr = best_t = None
    best_overlap = -1.0
    for d in days:
        day_start = civil_date_to_jd_ist_midnight(d)
        ov = _overlap_hours(day_start, day_start + 1.0, win_start, win_end)
        if ov > best_overlap:
            best_overlap = ov
            best_day = d
            sr = sunrise_on_ist_date(d, lat, lon)
            best_sr = sr
            best_t = tithi_number(sr) if sr is not None else -1
    if best_day is None:
        return None
    return EkadashiResult(
        best_day, "Shukla" if target_tithi == SHUKLA_EKADASHI else "Krishna",
        best_t if best_t is not None else -1, best_sr,
        "OBSERVE_ON_EKADASHI_END", [],
    )


def find_ekadashis(year: int, month: int, lat: float, lon: float) -> list:
    days = _days_in_month(year, month)
    results = []
    for target in EKADASHI_TITHIS:
        paksha = "Shukla" if target == SHUKLA_EKADASHI else "Krishna"
        occs = _scan_occurrences(days, target,
                                 lambda dd: sunrise_on_ist_date(dd, lat, lon))
        if occs:
            for d0, sr0, t0, rule, qdays in occs:
                results.append(EkadashiResult(d0, paksha, t0, sr0, rule, qdays))
        else:
            fb = _ekadashi_fallback(days, lat, lon, target)
            if fb is not None:
                results.append(fb)
    results.sort(key=lambda x: x.month_date)
    return results


# ---------- Generic observance finder ----------

def _find_observance_in_month(
    year: int, month: int, lat: float, lon: float,
    target_tithi: int, anchor_fn,
    fallback_rule_name: str,
) -> list:
    days = _days_in_month(year, month)
    occs = _scan_occurrences(days, target_tithi, anchor_fn)
    if occs:
        return [ObservanceResult(d0, t0, a0, rule, qdays)
                for d0, a0, t0, rule, qdays in occs]
    best = _max_overlap_fallback(days, lat, lon, target_tithi, anchor_fn)
    if best[0] is None:
        return []
    return [ObservanceResult(best[0], best[2], best[1], fallback_rule_name, [])]


# ---------- Shivaratri (tithi 29, midnight_end) ----------

def find_shivaratri(year: int, month: int, lat: float, lon: float) -> list:
    """Monthly Shivaratri: Krishna Chaturdashi (tithi 29) at END-of-day midnight."""
    results = _find_observance_in_month(
        year, month, lat, lon, SHIVARATRI,
        lambda dd: midnight_end_of_ist_date(dd),
        "OBSERVE_ON_SHIVARATRI_END",
    )
    results.sort(key=lambda x: x.month_date)
    return results


# ---------- Vinayaki (STEP 16c-2: tithi 4 + midday anchor) ----------

def find_vinayaki(year: int, month: int, lat: float, lon: float) -> list:
    """
    Monthly Vinayaki Chaturthi: Shukla Chaturthi (tithi 4) at MIDDAY
    (12:00 IST).

    STEP 16c-2: was tithi 19 (Krishna Chaturthi = Sankashti's tithi,
    wrong) at sunrise. Fixed to tithi 4 at midday per the post-mortem.
    """
    results = _find_observance_in_month(
        year, month, lat, lon, SHUKLA_CHATURTHI,
        lambda dd: midday_on_ist_date(dd),
        "OBSERVE_ON_VINAYAKI_END",
    )
    results.sort(key=lambda x: x.month_date)
    return results


# ---------- Purnima / Amavasya ----------

def find_purnima(year: int, month: int, lat: float, lon: float) -> list:
    results = _find_observance_in_month(
        year, month, lat, lon, PURNIMA,
        lambda dd: sunrise_on_ist_date(dd, lat, lon),
        "OBSERVE_ON_PURNIMA_END",
    )
    results.sort(key=lambda x: x.month_date)
    return results


def find_amavasya(year: int, month: int, lat: float, lon: float) -> list:
    results = _find_observance_in_month(
        year, month, lat, lon, AMAVASYA,
        lambda dd: sunrise_on_ist_date(dd, lat, lon),
        "OBSERVE_ON_AMAVASYA_END",
    )
    results.sort(key=lambda x: x.month_date)
    return results


# ---------- Base tithi finder ----------

def find_base_observance(
    year: int, month: int, lat: float, lon: float,
    tithi: int, fallback_rule_name: str,
) -> list:
    results = _find_observance_in_month(
        year, month, lat, lon, tithi,
        lambda dd: sunrise_on_ist_date(dd, lat, lon),
        fallback_rule_name,
    )
    results.sort(key=lambda x: x.month_date)
    return results


def find_shukla_pratipada(year, month, lat, lon):
    return find_base_observance(year, month, lat, lon,
                                SHUKLA_PRATIPADA, "OBSERVE_ON_PRATIPADA_END")


def find_krishna_ashtami(year, month, lat, lon):
    return find_base_observance(year, month, lat, lon,
                                KRISHNA_ASHTAMI, "OBSERVE_ON_ASHTAMI_END")


def find_shukla_chaturthi(year, month, lat, lon):
    return find_base_observance(year, month, lat, lon,
                                SHUKLA_CHATURTHI, "OBSERVE_ON_CHATURTHI_SHUKLA_END")


def find_shukla_chaturdashi(year, month, lat, lon):
    return find_base_observance(year, month, lat, lon,
                                SHUKLA_CHATURDASHI, "OBSERVE_ON_CHATURDASHI_SHUKLA_END")


def find_shukla_dashami(year, month, lat, lon):
    return find_base_observance(year, month, lat, lon,
                                SHUKLA_DASHAMI, "OBSERVE_ON_DASHAMI_END")