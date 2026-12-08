# Data Quality Report: Cricsheet IPL

Generated 2026-12-09 by `python -m pitchiq.data.quality`. All figures are computed from `data/processed/`.

- Source: https://cricsheet.org/downloads/ipl_male_json.zip
- Downloaded (UTC): 2026-12-08T19:20:14+00:00
- Archive SHA-256: `96095d5d091d155a459f99c20fcc5e641bcfe1812f81be5514e758a0ba0b5f4c`
- Licence: Open Data Commons Attribution License (ODC-BY) - https://cricsheet.org/licensing/

## Table sizes

| Table | Rows |
|---|---:|
| matches | 1,243 |
| innings | 2,514 |
| deliveries | 295,732 |
| wickets | 14,705 |
| players | 27,909 |
| replacements | 624 |
| venues | 36 |

## Coverage by season

| Season | Matches | No result | Ties | D/L | Reduced overs | Avg 1st-innings runs* | Split |
|---|---:|---:|---:|---:|---:|---:|---|
| 2008 | 58 | 0 | 0 | 2 | 4 | 163.3 | train |
| 2009 | 57 | 0 | 1 | 3 | 3 | 150.3 | train |
| 2010 | 60 | 0 | 1 | 0 | 0 | 164.8 | train |
| 2011 | 73 | 1 | 0 | 3 | 3 | 154.1 | train |
| 2012 | 74 | 0 | 0 | 0 | 1 | 158.4 | train |
| 2013 | 76 | 0 | 2 | 0 | 1 | 156.6 | train |
| 2014 | 60 | 0 | 1 | 1 | 2 | 163.7 | train |
| 2015 | 59 | 2 | 1 | 2 | 4 | 168.7 | train |
| 2016 | 60 | 0 | 0 | 4 | 4 | 164.3 | train |
| 2017 | 59 | 0 | 1 | 1 | 1 | 166.4 | train |
| 2018 | 60 | 0 | 0 | 3 | 3 | 172.1 | train |
| 2019 | 60 | 1 | 2 | 0 | 1 | 168.5 | train |
| 2020 | 60 | 0 | 4 | 0 | 0 | 169.5 | train |
| 2021 | 60 | 0 | 1 | 0 | 0 | 159.3 | train |
| 2022 | 74 | 0 | 0 | 0 | 0 | 171.1 | train |
| 2023 | 74 | 1 | 0 | 2 | 2 | 182.2 | train |
| 2024 | 71 | 0 | 0 | 0 | 1 | 190.1 | validation |
| 2025 | 74 | 3 | 1 | 1 | 2 | 190.6 | test |
| 2026 | 74 | 1 | 1 | 1 | 2 | 193.4 | test |

*Full 20-over matches without D/L only.

## Splits (chronological)

| Split | Seasons | Matches |
|---|---|---:|
| train | 2008–2023 | 1024 |
| validation | 2024–2024 | 71 |
| test | 2025–2026 | 148 |

## Results

- Matches with no innings played: 0
- Matches with only one innings: 6
- Super-over innings: 34 (in 16 matches)
- Matches played over more than one date (e.g. reserve day): 2 (dated by their first day)
- Toss decisions: field 825, bat 418
- Innings flagged with miscounted overs (umpire error in source): 8
- Matches with a missing city field: 51 (venue ID is present for all; city can be taken from the venue)

## Venues

Official venue IDs from the Cricsheet Venue Register merge renamed grounds (e.g. different historical names of the same stadium).

| Venue | Matches | Seasons | Names in raw data |
|---|---:|---|---|
| Wankhede Stadium, Mumbai | 132 | 2008–2026 | Wankhede Stadium, Mumbai |
| Eden Gardens, Kolkata | 107 | 2008–2026 | Eden Gardens, Kolkata |
| M Chinnaswamy Stadium, Bengaluru | 104 | 2008–2026 | M Chinnaswamy Stadium, Bangalore; M Chinnaswamy Stadium, Bengaluru |
| Arun Jaitley Stadium | 104 | 2008–2026 | Arun Jaitley Stadium; Feroz Shah Kotla, Delhi |
| MA Chidambaram Stadium | 98 | 2008–2026 | MA Chidambaram Stadium |
| Rajiv Gandhi International Stadium, Uppal | 90 | 2008–2026 | Rajiv Gandhi International Stadium, Uppal |
| Sawai Mansingh Stadium, Jaipur | 68 | 2008–2026 | Sawai Mansingh Stadium, Jaipur |
| Punjab Cricket Association Stadium, Mohali, Chandigarh | 61 | 2008–2023 | Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh; Punjab Cricket Association Stadium, Mohali, Chandigarh |
| Motera Stadium, Ahmedabad | 53 | 2010–2026 | Narendra Modi Stadium, Ahmedabad; Sardar Patel Stadium, Motera, Ahmedabad |
| Maharashtra Cricket Association Stadium, Pune | 51 | 2012–2022 | Maharashtra Cricket Association Stadium, Pune; Subrata Roy Sahara Stadium, Pune |
| Dubai International Cricket Stadium | 46 | 2014–2021 | Dubai International Cricket Stadium |
| Dr DY Patil Sports Academy, Navi Mumbai | 37 | 2008–2022 | Dr DY Patil Sports Academy, Navi Mumbai |
| Sheikh Zayed Stadium, Abu Dhabi | 37 | 2014–2021 | Sheikh Zayed Stadium, Abu Dhabi |
| Ekana Cricket Stadium, Lucknow | 29 | 2023–2026 | Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow |
| Sharjah Cricket Stadium | 28 | 2014–2021 | Sharjah Cricket Stadium |
| Brabourne Stadium, Mumbai | 27 | 2010–2022 | Brabourne Stadium, Mumbai |
| Himachal Pradesh Cricket Association Stadium, Dharamsala | 19 | 2010–2026 | Himachal Pradesh Cricket Association Stadium, Dharamsala |
| Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh | 17 | 2024–2026 | Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh |
| Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam | 17 | 2012–2025 | Andhra Cricket Association-Visakhapatnam District Cricket Association Stadium, Visakhapatnam |
| Kingsmead, Durban | 15 | 2009–2009 | Kingsmead, Durban |
| Centurion Park | 12 | 2009–2009 | SuperSport Park, Centurion |
| Saurashtra Cricket Association Stadium, Rajkot | 10 | 2016–2017 | Saurashtra Cricket Association Stadium, Rajkot |
| Holkar Cricket Stadium, Indore | 9 | 2011–2018 | Holkar Cricket Stadium, Indore |
| Shaheed Veer Narayan Singh International Stadium, Raipur | 8 | 2013–2026 | Shaheed Veer Narayan Singh International Stadium, Raipur |
| Wanderers Stadium, Johannesburg | 8 | 2009–2009 | Wanderers Stadium, Johannesburg |
| Barsapara Cricket Stadium, Guwahati | 8 | 2023–2026 | Barsapara Cricket Stadium, Guwahati |
| St George's Park, Gqeberha | 7 | 2009–2009 | St George's Park, Port Elizabeth |
| Barabati Stadium, Cuttack | 7 | 2010–2014 | Barabati Stadium, Cuttack |
| Newlands, Cape Town | 7 | 2009–2009 | Newlands, Cape Town |
| JSCA International Stadium Complex, Ranchi | 7 | 2013–2015 | JSCA International Stadium Complex, Ranchi |
| Nehru Stadium, Kochi | 5 | 2011–2011 | Nehru Stadium, Kochi |
| Green Park, Kanpur | 4 | 2016–2017 | Green Park, Kanpur |
| Buffalo Park, KuGumpo City | 3 | 2009–2009 | Buffalo Park, East London |
| Diamond Oval, Kimberley | 3 | 2009–2009 | Diamond Oval, Kimberley |
| Vidarbha Cricket Association Stadium, Jamtha, Nagpur | 3 | 2010–2010 | Vidarbha Cricket Association Stadium, Jamtha, Nagpur |
| Mangaung Oval, Bloemfontein | 2 | 2009–2009 | Mangaung Oval, Bloemfontein |

## Integrity checks

| Check | Failures | Examples | Note |
|---|---:|---|---|
| Match has an official venue ID | 0 |  |  |
| Venue ID found in Cricsheet Venue Register | 0 |  |  |
| Teams mapped to a franchise | 0 |  |  |
| Target = first-innings runs + 1 (matches without D/L) | 0 |  |  |
| Win by runs: winner batted first and margin matches scores | 0 |  |  |
| Win by wickets: winner batted second and reached the target | 0 |  | Margin check assumes 10 wickets available |
| Legal balls within over limit (innings without umpire miscount) | 0 |  | Innings with a source-flagged miscounted over (e.g. a 7-ball over) are allowed |
| Wickets at most 10 | 0 |  |  |
| Innings runs equal sum of deliveries | 0 |  |  |
| Batter has a Cricsheet person ID | 0 |  |  |
| Player has a Cricsheet person ID | 0 |  |  |
