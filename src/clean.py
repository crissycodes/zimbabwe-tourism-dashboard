"""Load and prepare the World Bank tourism data."""
import pandas as pd

NUMERIC = ["arrivals", "receipts_usd", "receipts_pct_exports"]
BASE_YEAR = 2019  # last normal year before COVID-19


def load_and_clean(path="data/raw/worldbank_tourism.csv"):
    df = pd.read_csv(path)

    # Blank means "no published value", never zero, so keep NaN as NaN
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["year"] = df["year"].astype(int)

    # Index: each country's arrivals relative to its own 2019 (=100).
    # A country with no 2019 value gets NaN, we never guess a base.
    base = df[df["year"] == BASE_YEAR].set_index("iso3")["arrivals"]
    df["arrivals_index"] = df["arrivals"] / df["iso3"].map(base) * 100

    # Rough spend per arrival, only where both values exist.
    # Both series may not cover exactly the same visitors, so label it "rough".
    df["receipts_per_arrival"] = df["receipts_usd"] / df["arrivals"]

    return df.sort_values(["country", "year"]).reset_index(drop=True)


def coverage(df, col="arrivals"):
    """First year, last year and number of years with data, per country."""
    c = df.dropna(subset=[col]).groupby("country")["year"].agg(["min", "max", "count"])
    return c.rename(columns={"min": "first_year", "max": "last_year", "count": "years_with_data"})