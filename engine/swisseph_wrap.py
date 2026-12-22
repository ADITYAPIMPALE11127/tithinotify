"""
swisseph wrapper. STEP 8: adds sunset alongside sunrise/moonrise.

Conventions (per PROJECT FACTS):
- Lahiri ayanamsa (set at import).
- Moonrise / sunrise / sunset: disc-centre, no refraction
  (matches Drik Panchang).
- All returned times are UT (Julian Day).
"""
import swisseph as swe
import engine.ephe  # noqa: F401  (sets ephe path before we call swe)

swe.set_sid_mode(swe.SIDM_LAHIRI)

_RISE_FLAGS = swe.BIT_DISC_CENTER
_SET_FLAGS = swe.BIT_DISC_CENTER


def jd_utc(year: int, month: int, day: int, hour: float = 0.0) -> float:
    return swe.julday(year, month, day, hour)


def sun_sidereal_longitude(jd_ut: float) -> float:
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    return swe.calc_ut(jd_ut, swe.SUN, flags)[0][0] % 360.0


def moon_sidereal_longitude(jd_ut: float) -> float:
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    return swe.calc_ut(jd_ut, swe.MOON, flags)[0][0] % 360.0


def sunrise(jd_start_ut: float, lat: float, lon: float) -> float:
    res, tret = swe.rise_trans(
        jd_start_ut, swe.SUN,
        swe.CALC_RISE | _RISE_FLAGS,
        (lon, lat, 0.0),
    )
    if res != 0:
        raise RuntimeError(f"sunrise failed (rc={res}) at jd={jd_start_ut}")
    return tret[0]


def sunset(jd_start_ut: float, lat: float, lon: float) -> float:
    res, tret = swe.rise_trans(
        jd_start_ut, swe.SUN,
        swe.CALC_SET | _SET_FLAGS,
        (lon, lat, 0.0),
    )
    if res != 0:
        raise RuntimeError(f"sunset failed (rc={res}) at jd={jd_start_ut}")
    return tret[0]


def moonrise(jd_start_ut: float, lat: float, lon: float) -> float:
    res, tret = swe.rise_trans(
        jd_start_ut, swe.MOON,
        swe.CALC_RISE | _RISE_FLAGS,
        (lon, lat, 0.0),
    )
    if res != 0:
        raise RuntimeError(f"moonrise failed (rc={res}) at jd={jd_start_ut}")
    return tret[0]


def _elongation_deg(jd_ut: float) -> float:
    return (moon_sidereal_longitude(jd_ut)
            - sun_sidereal_longitude(jd_ut)) % 360.0


def tithi_number(jd_ut: float) -> int:
    return int(_elongation_deg(jd_ut) // 12.0) + 1


def tithi_end(jd_ut_start: float) -> float:
    e0 = _elongation_deg(jd_ut_start)
    target = (int(e0 // 12.0) + 1) * 12.0
    lo = jd_ut_start
    hi = jd_ut_start + 2.0
    while _crossed(lo, hi, target) is False:
        hi += 1.0
        if hi - jd_ut_start > 5.0:
            raise RuntimeError("tithi_end: boundary not found within 5 days")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if _crossed(lo, mid, target):
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def _crossed(lo: float, hi: float, target: float) -> bool:
    e_lo = _elongation_deg(lo)
    e_hi = _elongation_deg(hi)
    if e_hi < e_lo:
        e_hi += 360.0
    t = target
    if t < e_lo:
        t += 360.0
    return e_lo < t <= e_hi