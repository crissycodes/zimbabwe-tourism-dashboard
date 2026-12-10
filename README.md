# Zimbabwe Tourism Dashboard

Interactive dashboard comparing Zimbabwe's international tourism arrivals and receipts with eight Southern and East African neighbours, using World Bank and UN Tourism open data. Shows long-run trends up to 2019-2020, the COVID-19 collapse in arrivals, and where the data runs out.

**Live app:** [Open the dashboard](https://zimbabwe-tourism-dashboard.streamlit.app)

![Dashboard screenshot 1](docs/summary.png)
![Dashboard screenshot](docs/screenshot.png)

## Why I built this
I'm a software engineer in Victoria Falls, working in the tourism industry and studying for an MSc in Data Science. I wanted to look at the public data behind the sector I work in, and to practise documenting data quality honestly.

## What it does
- **Arrivals:** compare countries over time, with an optional log scale because South Africa is far larger than the others. Each line stops where that country's data stops.
- **COVID shock:** each country's 2020 arrivals as a percentage of its own 2019 level (index 2019 = 100).
- **Receipts:** tourism receipts in US$, as a share of exports, and a rough receipts-per-arrival figure.
- **Data availability:** a country-by-year grid showing where each indicator has a published value.

## Data
- **Source:** World Bank World Development Indicators, accessed through the World Bank Indicators API (v2). No API key is needed.
- **Arrivals:** originally compiled by UN Tourism (formerly the World Tourism Organization). Licence: CC BY-4.0.
- **Retrieved:** 10 Dec 2026
- **File:** `data/raw/worldbank_tourism.csv` (234 rows: 9 countries × 26 years, 2000-2025)
- **Rebuild it:** `python src/fetch_worldbank.py`

### Indicators
| Column | World Bank code | Meaning |
|---|---|---|
| `arrivals` | `ST.INT.ARVL` | International tourism, number of arrivals |
| `receipts_usd` | `ST.INT.RCPT.CD` | International tourism receipts, current US$ |
| `receipts_pct_exports` | `ST.INT.RCPT.XP.ZS` | Tourism receipts as % of total exports |

Two columns are calculated in `src/clean.py`:
- `arrivals_index`: arrivals relative to the same country's 2019 value (2019 = 100). Left blank if the country has no 2019 value.
- `receipts_per_arrival`: receipts divided by arrivals, where both exist. A rough measure only.

### Countries
Zimbabwe (ZWE), South Africa (ZAF), Zambia (ZMB), Botswana (BWA), Namibia (NAM), Mozambique (MOZ), Tanzania (TZA), Kenya (KEN), Malawi (MWI).

## Data quality notes
- **Many cells are blank.** Of 234 rows, 175 have an arrivals value, 164 have receipts in US$, and 152 have receipts as a share of exports. A blank means no value was published, not zero, so blanks are never filled with 0.
- **No country has arrivals data after 2020.** Only Namibia, South Africa, Zambia and Zimbabwe have a 2020 value. Kenya, Mozambique and Tanzania stop at 2019, and Botswana and Malawi at 2018. Botswana has only 13 years of values. A post-COVID recovery therefore can't be shown from this data.
- **Receipts as a share of exports starts in 2009** for Zimbabwe.
- **Zimbabwe's 2000-2008 values fluctuate sharply** (for example, receipts of $61M in 2003 and $338M in 2006), so the dashboard's default window is 2009-2020.
- Each indicator was fetched page by page, and row counts were reconciled against the expected 9 countries × 26 years (234 rows).

## Key findings
*Arrivals, each country compared with its own 2019 level.*

| Country | Arrivals 2019 | Arrivals 2020 | 2020 as % of 2019 |
|---|---|---|---|
| Namibia | 1,651,000 | 187,100 | about 11% |
| South Africa | 14,797,000 | 3,886,600 | about 26% |
| Zimbabwe | 2,294,000 | 639,000 | about 28% |
| Zambia | 1,266,000 | 502,000 | about 40% |

- **The 2020 fall was severe everywhere the data exists,** ranging from about 60% (Zambia) to about 89% (Namibia).
- **Zimbabwe's tourism receipts fell from $285M in 2019 to $66M in 2020** (about 77%), and tourism's share of exports fell from about 5.4% to about 1.3%.
- **The other five countries can't be compared for 2020,** because they have no 2020 arrivals value in this dataset.

These figures describe relative change within each country. Countries count arrivals differently, so they are not evidence that one country attracts more visitors than another.

## Limitations
- **Arrivals are not counted the same way in every country.** Some use border statistics, others hotel data, and some count only air arrivals. When tourist counts are unavailable, visitor counts are used instead. Each country is best compared with its own history, not directly with another country's level.
- Arrivals count trips, not people. A person who visits three times is counted three times.
- Receipts are in **current** US dollars, not adjusted for inflation.
- Receipts per arrival is a rough measure, because the two series may not cover exactly the same visitors.
- Data for the latest years lags behind real events, and this dataset ends in 2020 for every country.

## Run locally
```bash
git clone https://github.com/crissycodes/zimbabwe-tourism-dashboard.git
cd zimbabwe-tourism-dashboard
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell
# source .venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
├── app.py                      # Streamlit app
├── src/
│   ├── clean.py                # Loading, index and per-arrival calculations
│   └── fetch_worldbank.py      # Downloads the data from the World Bank API
├── data/raw/worldbank_tourism.csv  # Dataset used by the app
└── requirements.txt
```

## Tech stack
Python, pandas, requests, Streamlit, Plotly.

## Next steps
- Add insights from my work in Victoria Falls on what lies behind Zimbabwe's trends
- Check whether national or UN Tourism sources publish figures after 2020
- Adjust receipts for inflation
- Add a synthetic bookings view (clearly labelled as synthetic)

## Licence and attribution
Code: MIT. Data: World Bank World Development Indicators; arrivals originally from UN Tourism, used under CC BY-4.0.

## Author
**Christopher Kada** · [LinkedIn](https://www.linkedin.com/in/christopherkada) · [GitHub](https://github.com/crissycodes)