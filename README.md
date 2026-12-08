# PitchIQ

**An Explainable AI Platform for Pre-Match Cricket Intelligence with Accessible Voice-Based Analysis**

PitchIQ analyses an upcoming IPL (T20) match from several independent angles (pitch behaviour, weather,
venue history, teams and players), fuses those findings into one explainable pre-match report with
confidence and uncertainty, and lets users explore it through a grounded conversational assistant.
Users can complete the whole workflow by voice, so the platform is usable by visually impaired users.

> Status: early development. See [docs/PROGRESS.md](docs/PROGRESS.md) for what is built so far.
> No results are reported in this repository until they have been measured.

## Modules

| # | Module | What it does |
|---|--------|--------------|
| 1 | Pitch behaviour intelligence | Learns how a venue's pitch plays from ball-by-ball data: phase-wise scoring, pace vs spin effectiveness, change across innings, recent trend, pitch-type clustering |
| 2 | Weather & dew intelligence | Match-time weather (temperature, humidity, dew point, rain, wind, cloud) and a dew-risk estimate |
| 3 | Venue intelligence | Historical first-innings scores, bat-first vs chase results, wicket and boundary patterns |
| 4 | Team & match intelligence | Player form, strike rates, economy, matchups, team strengths and weaknesses |
| 5 | Fusion engine | Combines module outputs into calibrated predictions (score ranges, outcome probabilities) with an ablation study of each module's contribution |
| 6 | Conversational assistant | Local open-weight LLM that answers only from engine outputs via tool calls |
| 7 | Voice & accessibility | Speech-to-text, text-to-speech, voice-only workflow, screen-reader and keyboard support |

## Principles

- Free and open data and models only; no paid APIs.
- No fabricated data, predictions or metrics. Illustrative examples are labelled as such.
- Chronological train/validation/test splits to avoid data leakage.
- Every module is built and evaluated on its own before integration.

## Project layout

```
configs/        configuration files
data/raw/       downloaded source data (not committed)
data/interim/   intermediate files (not committed)
data/processed/ cleaned tables (not committed)
docs/           progress log and documentation
notebooks/      exploration notebooks
src/pitchiq/    Python package
tests/          automated tests
```

## Setup

Requires Python 3.11–3.13.

```bash
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Building the data

```bash
python -m pitchiq.data.download   # Cricsheet IPL JSON + Venue Register into data/raw/
python -m pitchiq.data.build      # clean Parquet tables into data/processed/
python -m pitchiq.data.quality    # integrity checks + docs/data_quality_report.md
pytest
```

Scope: IPL matches, 2008 onwards.

## Data sources

See [DATA_SOURCES.md](DATA_SOURCES.md) for sources, licences and attribution.
