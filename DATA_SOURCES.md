# Data Sources

Every source must be checked for licence, usage limits and attribution before it is integrated.
Status column: `planned` (not yet used), `verified` (licence checked and recorded), `in use`.

| Source | Used for | Licence / terms | Attribution required | Status |
|--------|----------|-----------------|----------------------|--------|
| [Cricsheet](https://cricsheet.org/) IPL match data (`ipl_male_json.zip`, JSON format 1.3.0) | Ball-by-ball IPL data, 2008–2026 | [Open Data Commons Attribution License (ODC-BY)](https://opendatacommons.org/licenses/by/1.0/), confirmed on https://cricsheet.org/licensing/ on 2026-12-09 | Yes | in use |
| [Cricsheet Venue Register](https://cricsheet.org/register/) (`venues.csv`, `venue_names.csv`) | Official venue IDs that merge renamed grounds | ODC-BY (same page) | Yes | in use |
| [Open-Meteo](https://open-meteo.com/) | Historical and forecast weather | Data under CC BY 4.0; free API for non-commercial use, to be re-checked | Yes | planned |
| Venue coordinates | Linking venues to weather | Compiled by hand by the project team from public maps | n/a | planned |

## Attribution

> Ball-by-ball and venue data from [Cricsheet](https://cricsheet.org/), made available under the
> Open Data Commons Attribution License. PitchIQ transforms this data into derived tables.

## Download record

| Source | Downloaded (UTC) | Version / checksum |
|--------|------------------|--------------------|
| Cricsheet IPL JSON | 2026-12-08T19:20:14 | 1,243 match files, SHA-256 `96095d5d091d155a459f99c20fcc5e641bcfe1812f81be5514e758a0ba0b5f4c` |
| Cricsheet Venue Register | 2026-12-09 | downloaded by `python -m pitchiq.data.download` |

## Notes

- Raw data is not committed to this repository. `python -m pitchiq.data.download` fetches it into `data/raw/`.
- Cricsheet updates files over time, so a fresh download may differ from the record above.
