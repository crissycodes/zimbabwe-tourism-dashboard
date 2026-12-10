# Zimbabwe Tourism Dashboard

Interactive dashboard comparing Zimbabwe's international tourism arrivals and receipts with Southern and East African neighbours, using World Bank and UN Tourism open data.

## Why I built this
I'm a software engineer in Victoria Falls, working in the tourism industry and studying for an MSc in Data Science. I wanted to look at the public data behind the sector I work in, and to practise documenting data quality honestly.

## Data
- **Source:** World Bank World Development Indicators, accessed through the World Bank Indicators API (v2). No API key is needed.
- **Arrivals:** originally compiled by UN Tourism (formerly the World Tourism Organization). Licence: CC BY-4.0.
- **Retrieved:** DD Month YYYY *(fill in the date you ran the fetch)*
- **File:** `data/worldbank_tourism.csv` (234 rows: 9 countries × 26 years, 2000-2025)
- **Rebuild it:** `python src/fetch_worldbank.py`

### Indicators
| Column | World Bank code | Meaning |
|---|---|---|
| `arrivals` | `ST.INT.ARVL` | International tourism, number of arrivals |
| `receipts_usd` | `ST.INT.RCPT.CD` | International tourism receipts, current US$ |
| `receipts_pct_exports` | `ST.INT.RCPT.XP.ZS` | Tourism receipts as % of total exports |

### Countries
Zimbabwe (ZWE), South Africa (ZAF), Zambia (ZMB), Botswana (BWA), Namibia (NAM), Mozambique (MOZ), Tanzania (TZA), Kenya (KEN), Malawi (MWI).

### Columns
Each row is one country in one year: `country`, `iso3`, `year`, `arrivals`, `receipts_usd`, `receipts_pct_exports`.

## Data quality notes
- **Many cells are blank.** Of 234 rows, 175 have an arrivals value, 164 have receipts in US$, and 152 have receipts as a share of exports. A blank means no value was published, not zero, so blanks are never filled with 0.
- **Zimbabwe's values stop at 2020.** Arrivals and receipts are empty for 2021-2025, so no post-COVID recovery can be shown for Zimbabwe from this data.
- **Receipts as a share of exports starts in 2009** for Zimbabwe.
- **Zimbabwe's 2000-2008 values fluctuate sharply** (for example, receipts of $61M in 2003 and $338M in 2006), so the main comparison window is 2009 onwards.
- Page-by-page fetching reconciles row counts against the expected 9 countries × 26 years for each indicator.

## Limitations
- **Arrivals are not counted the same way in every country.** Some use border statistics, others hotel data, and some count only air arrivals. When tourist counts are unavailable, visitor counts are used instead. Each country is best compared with its own history, not directly with another country's level.
- Arrivals count trips, not people. A person who visits three times is counted three times.
- Receipts are in **current** US dollars, not adjusted for inflation.
- Receipts per arrival is a rough measure, because the two series may not cover exactly the same visitors.
- Data for the latest years lags behind real events.

## Run locally
```bash
git clone https://github.com/crissycodes/zimbabwe-tourism-dashboard.git
cd zimbabwe-tourism-dashboard
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell
# source .venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

## Tech stack
Python, pandas, requests. Streamlit and Plotly for the dashboard.

## Licence and attribution
Code: MIT. Data: World Bank World Development Indicators; arrivals originally from UN Tourism, used under CC BY-4.0.

## Author
**Christopher Kada** · [LinkedIn](https://www.linkedin.com/in/christopherkada) · [GitHub](https://github.com/crissycodes)