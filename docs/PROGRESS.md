# Progress Log

Newest entries at the top. Only measured results are recorded here.

## 2026-12-09 — Project setup

- Repository cloned to the development laptop and project structure created.
- Scope decided: T20 first. Pitch analysis is data-driven (ball-by-ball data) instead of image-based,
  because no reliable, licensed pitch-image dataset is available. An image module may be added later
  as an optional extra.
- Hardware note: Windows reports only Intel UHD Graphics on the dev laptop (no NVIDIA GPU detected).
  Plan: CPU for data work, small quantised LLM and faster-whisper (int8) locally; GPU training on
  Kaggle/Colab free tiers when needed.

### Open decisions

- Which T20 competitions to include (T20 internationals, IPL, other leagues).

## Roadmap

| Step | Item | Status |
|------|------|--------|
| 0 | Project setup | done |
| 1 | Cricsheet data pipeline + data quality report + chronological splits | next |
| 2 | Venue intelligence | not started |
| 3 | Pitch behaviour intelligence | not started |
| 4 | Team & match intelligence | not started |
| 5 | Weather & dew intelligence | not started |
| 6 | Fusion engine + ablation study | not started |
| 7 | Conversational assistant | not started |
| 8 | Voice & accessibility | not started |
| 9 | Backend + frontend | not started |
| 10 | End-to-end testing and evaluation | not started |
