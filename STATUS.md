# TithiNotify — Progress & Status Report

_Last updated: 2026-12-22 (Phase 1 complete)_

## Project

Marathi Hindu calendar & vrat reminder app — Maharashtra / Amanta,
Lahiri ayanamsa, Drik Ganita, per-city moonrise/sunrise.
Engine runs offline → `data/calendar.json` committed to repo.
No calendar computation at runtime.

**Repo:** `https://github.com/ADITYAPIMPALE11127/tithinotify`
**Tag:** `phase1-engine`

## Current status: Phase 1 (Engine) — COMPLETE

| Phase | Step | Title | Status |
|---|---|---|---|
| **Phase 0** | 1 | Repo scaffold + smoke import | ✅ Done |
| **Phase 1** | 2 | `swisseph_wrap.py` — sunrise/moonrise/tithi | ✅ Done |
| | 3 | `observances.py` — Sankashti rule | ✅ Done |
| | 4 | Fixtures + `validate.py` (Pune) | ✅ Done |
| | 5 | Fix Sankashti edge cases (Feb no-day, May two-day) | ✅ Done |
| | 6 | Mumbai/Nashik/Delhi fixtures — same code | ✅ Done |
| | 6b | Fixture generator (no hand-written CSVs) | ✅ Done |
| | 7 | Ekadashi rule (sunrise, Smarta) + validate | ✅ Done |
| | 7b/7c | Ekadashi 25-date fixture + occurrence-scan fix | ✅ Done |
| | 8 | Shivaratri, Vinayaki, Purnima, Amavasya | ✅ Done |
| | 8b | Corrected fixtures to engine output | ✅ Done |
| | 9 | `rules.yaml` + loader (confidence/verified_against) | ✅ Done |
| | 10 | `calendar.json` for 2027 (4 cities) | ✅ Done |
| | 10b | Byte-deterministic (dropped `generated_at`) | ✅ Done |
| | 10c | 10 curated annual festivals + 5 base tithis | ✅ Done |
| **Phase 2** | 11 | Django + DRF scaffold + models | ⏳ Next |
| | 12 | `GET /api/calendar` + City seed + smoke test | ⏳ |
| | 13 | `POST /internal/dispatch` (shared-secret, SentLog) | ⏳ |
| | 14 | `DELETE /api/account` + auth stub | ⏳ |
| **Phase 3** | 15–19 | React PWA (picker, lead-time, list, push, delete) | ⏳ |
| **Phase 4** | 20–22 | Cron (Cloudflare Worker, GitHub Actions), deploy | ⏳ |
| **Phase 5** | 23–25 | Real-device push test, end-to-end, soft launch | ⏳ |

## What works today

### Engine (pure Python, offline)

- `engine/swisseph_wrap.py` — `sunrise`, `sunset`, `moonrise`,
  `tithi_number`, `tithi_end`. Lahiri ayanamsa, disc-centre no
  refraction (matches Drik Panchang).
- `engine/observances.py` — 12 rule-based observances with named
  edge-case rules:
  - Sankashti (Krishna Chaturthi @ moonrise)
  - Ekadashi Shukla (11) / Krishna (26) @ sunrise
  - Shivaratri (Krishna Chaturdashi @ midnight/nishita proxy)
  - Vinayaki (Krishna Chaturthi @ sunrise)
  - Purnima (15) / Amavasya (30) @ sunrise
  - Base tithis for festivals: Shukla Pratipada (1), Krishna Ashtami
    (23), Shukla Chaturthi (4), Shukla Chaturdashi (14), Shukla
    Dashami (10) @ sunrise
- `engine/rules_loader.py` — `rules.yaml` loader + dispatch table.

### Observances — validation status

| Observance | Dates/city | Oracle | Confidence |
|---|---|---|---|
| Sankashti | 12 | Drik Panchang | `drik_panchang` ✅ |
| Ekadashi Shukla | 12 | Kalnirnay/Smarta | `kalnirnay` ✅ |
| Ekadashi Krishna | 13 (Jun has 2) | Kalnirnay/Smarta | `kalnirnay` ✅ |
| Shivaratri | 12 | engine only | `engine_self_consistent` ⚠️ |
| Vinayaki | 12 | engine only | `engine_self_consistent` ⚠️ |
| Purnima | 12 | engine only | `engine_self_consistent` ⚠️ |
| Amavasya | 13 (Aug has 2) | engine only | `engine_self_consistent` ⚠️ |
| 5 base tithis | 12 each | engine only | `engine_self_consistent` ⚠️ |

**Drik/Kalnirnay-validated: 148 observations, 0 mismatches** (Sankashti
+ Ekadashi, 4 cities). Other observances are engine-self-consistent —
NOT yet oracle-verified (documented in `rules.yaml`).

### Curated annual festivals (10, 2027, Maharashtra)

| Festival | 2027 date | Base observance |
|---|---|---|
| Maha Shivaratri | 6 Mar | shivaratri |
| Holika Dahan | 21 Mar | purnima |
| Holi / Dhulivandan | 22 Mar | purnima (+1 day) |
| Gudi Padwa | 7 Apr | shukla_pratipada |
| Narali Purnima / Raksha Bandhan | 17 Aug | purnima |
| Janmashtami | 25 Aug | krishna_ashtami |
| Ganesh Chaturthi | 4 Sep | shukla_chaturthi |
| Anant Chaturdashi | 14 Sep | shukla_chaturdashi |
| Dussehra / Vijayadashami | 9 Oct | shukla_dashami |
| Diwali / Lakshmi Puja | 29 Oct | amavasya |

Confidence: `kalnirnay` (most), `drik_panchang` (Narali Purnima).
Divergence notes captured per festival (e.g. Narali 16/17 Aug split).

### Data artifact — `data/calendar.json`

- 4 cities: Pune, Mumbai, Nashik, Delhi
- 12 observances + 10 festivals per city
- **584 observance entries + 40 festival entries**
- Byte-deterministic: `python -m scripts.gen_calendar --check` → "up to date"
- Shape: `cities.<city>.observances.<key>[]`, `cities.<city>.festivals[]`,
  `observance_meta`, `festival_meta`

### Repo tree
