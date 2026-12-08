# Progress Log

Newest entries at the top. Only measured results are recorded here.

## 2026-12-09 — Step 1: IPL data pipeline

- Scope set to **IPL only**.
- Downloaded Cricsheet IPL ball-by-ball data: 1,243 matches, seasons 2008–2026 (JSON format 1.3.0).
  Licence confirmed as ODC-BY.
- Built clean Parquet tables: matches, innings, deliveries (295,732), wickets, players,
  replacements, venues.
- Venues identified by Cricsheet's official Venue Register IDs (36 venues), so renamed grounds such
  as Feroz Shah Kotla / Arun Jaitley Stadium are one venue.
- Teams mapped to franchises in `configs/team_franchises.csv` (renames merged; Deccan Chargers vs
  Sunrisers and Gujarat Lions vs Titans kept separate).
- Chronological splits in `configs/splits.toml`: train 2008–2023 (1,024 matches),
  validation 2024 (71), test 2025–2026 (148).
- Impact-player substitutions appear in the data from 2023. Average first-innings score (full
  20-over, non-D/L matches) was 171.1 in 2022, 182.2 in 2023 and above 190 in 2024–2026, so
  validation and test sit inside the impact-player era and an `impact_player_era` flag is stored.
- All 11 integrity checks pass (see [data_quality_report.md](data_quality_report.md)).
  8 innings contain umpire-miscounted overs recorded by the source; they are kept and flagged.
- 10 unit tests for the parser pass.

## 2026-12-09 — Project setup

- Repository cloned to the development laptop and project structure created.
- Scope decided: T20 first. Pitch analysis is data-driven (ball-by-ball data) instead of image-based,
  because no reliable, licensed pitch-image dataset is available. An image module may be added later
  as an optional extra.
- Hardware note: Windows reports only Intel UHD Graphics on the dev laptop (no NVIDIA GPU detected).
  Plan: CPU for data work, small quantised LLM and faster-whisper (int8) locally; GPU training on
  Kaggle/Colab free tiers when needed.

## Roadmap

| Step | Item | Status |
|------|------|--------|
| 0 | Project setup | done |
| 1 | Cricsheet data pipeline + data quality report + chronological splits | done |
| 2 | Venue intelligence | next |
| 3 | Pitch behaviour intelligence | not started |
| 4 | Team & match intelligence | not started |
| 5 | Weather & dew intelligence | not started |
| 6 | Fusion engine + ablation study | not started |
| 7 | Conversational assistant | not started |
| 8 | Voice & accessibility | not started |
| 9 | Backend + frontend | not started |
| 10 | End-to-end testing and evaluation | not started |
