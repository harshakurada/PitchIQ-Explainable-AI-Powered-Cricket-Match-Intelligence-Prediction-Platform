# Data Sources

Every source must be checked for licence, usage limits and attribution before it is integrated.
Status column: `planned` (not yet used), `verified` (licence checked and recorded), `in use`.

| Source | Used for | Licence / terms | Attribution required | Status |
|--------|----------|-----------------|----------------------|--------|
| [Cricsheet](https://cricsheet.org/) | Ball-by-ball T20 match data | Open Data Commons Attribution License (ODC-BY), to be re-checked on the site before download | Yes | planned |
| [Open-Meteo](https://open-meteo.com/) | Historical and forecast weather | Data under CC BY 4.0; free API for non-commercial use, to be re-checked | Yes | planned |
| Venue coordinates | Linking venues to weather | Compiled by hand by the project team from public maps | n/a | planned |

## Notes

- Raw data is not committed to this repository. Scripts download it into `data/raw/`.
- Record the download date and data version of each source here when it is first used.
