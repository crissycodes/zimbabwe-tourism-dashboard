"""Fetch tourism indicators from the World Bank Indicators API (v2).

Arrivals data originates from UN Tourism; licence CC BY-4.0.
"""
import os
import requests
import pandas as pd

COUNTRIES = ["ZWE", "ZAF", "ZMB", "BWA", "NAM", "MOZ", "TZA", "KEN", "MWI"]
START, END = 2000, 2025
INDICATORS = {
    "ST.INT.ARVL": "arrivals",
    "ST.INT.RCPT.CD": "receipts_usd",
    "ST.INT.RCPT.XP.ZS": "receipts_pct_exports",
}


def fetch(code):
    url = f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}/indicator/{code}"
    rows, page = [], 1
    while True:
        r = requests.get(url, params={"format": "json", "per_page": 1000,
                                      "date": f"{START}:{END}", "page": page}, timeout=60)
        r.raise_for_status()
        meta, data = r.json()
        rows += data
        if page >= meta["pages"]:
            break
        page += 1
    df = pd.DataFrame([{"country": d["country"]["value"], "iso3": d["countryiso3code"],
                        "year": int(d["date"]), INDICATORS[code]: d["value"]}
                       for d in rows])
    expected = len(COUNTRIES) * (END - START + 1)
    print(f"{code}: {len(df)} rows (expected {expected}), "
          f"{df[INDICATORS[code]].notna().sum()} with a value")
    return df


if __name__ == "__main__":
    frames = [fetch(c) for c in INDICATORS]
    df = frames[0]
    for f in frames[1:]:
        df = df.merge(f, on=["country", "iso3", "year"], how="outer")
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/raw/worldbank_tourism.csv", index=False)
    print("saved", df.shape)