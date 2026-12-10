import plotly.express as px
import streamlit as st

from src.clean import BASE_YEAR, coverage, load_and_clean

st.set_page_config(page_title="Zimbabwe Tourism Dashboard", layout="wide")


@st.cache_data
def get_data():
    # Cached so the CSV is only read and prepared once per session
    return load_and_clean("data/raw/worldbank_tourism.csv")


df = get_data()

MEASURES = {
    "receipts_usd": "Tourism receipts (current US$)",
    "receipts_pct_exports": "Tourism receipts (% of total exports)",
    "receipts_per_arrival": "Receipts per arrival (US$, rough)",
}
RAW_INDICATORS = {
    "arrivals": "International arrivals",
    "receipts_usd": "Tourism receipts (US$)",
    "receipts_pct_exports": "Receipts (% of exports)",
}

st.title("Zimbabwe Tourism Dashboard")
st.caption(
    "Zimbabwe and eight neighbours. Source: World Bank World Development "
    "Indicators (arrivals originally from UN Tourism). A blank means no value "
    "was published, not zero."
)

# ---- Sidebar ----
st.sidebar.header("Filters")
all_countries = sorted(df["country"].unique())
defaults = [c for c in ["Zimbabwe", "South Africa", "Zambia", "Namibia"] if c in all_countries]
chosen = st.sidebar.multiselect("Countries", all_countries, default=defaults)
years = st.sidebar.slider(
    "Years", int(df["year"].min()), int(df["year"].max()), (2009, 2020)
)

with st.sidebar.expander("About this dashboard"):
    st.markdown("""
**About the project**
This dashboard compares international tourism in Zimbabwe with eight Southern and East African neighbours: South Africa, Zambia, Botswana, Namibia, Mozambique, Tanzania, Kenya and Malawi.

**About me**
I'm Christopher Kada, a software engineer in Victoria Falls, Zimbabwe, working in the tourism industry and studying for an MSc in Data Science. I built this to explore the public data behind the sector I work in.

**Data**
World Bank World Development Indicators (2000-2025 requested). Arrivals were originally compiled by UN Tourism and are licensed CC BY-4.0. Data retrieved: DD Month YYYY.

**How to read it**
- *Arrivals* are counted differently by country (border counts, hotel data, air arrivals only), so compare each country with its own history, not with another country's level.
- *Index (2019 = 100)* shows a country's arrivals relative to its own 2019.
- *Receipts* are in current US dollars, not adjusted for inflation.
- *Receipts per arrival* is a rough figure, because the two series may not cover the same visitors.
- A *blank* means no value was published. It does not mean zero.

**What it can't show**
No country in this dataset has arrivals data after 2020, so a recovery can't be measured here.

[GitHub](https://github.com/crissycodes) · [LinkedIn](https://www.linkedin.com/in/christopherkada)
""")

if not chosen:
    st.info("Select at least one country in the sidebar.")
    st.stop()

sub = df[df["country"].isin(chosen) & df["year"].between(*years)]
cov = coverage(df)  # first/last year with arrivals data, per country

tab0, tab1, tab2, tab3, tab4 = st.tabs(
    ["Summary", "Arrivals", "COVID shock (2019 = 100)", "Receipts", "Data availability"]
)

with tab0:
    st.subheader("What the data shows")
    st.markdown("""
- **Arrivals fell sharply in 2020 wherever data exists:** to about 11% of the 2019 level in Namibia, 26% in South Africa, 28% in Zimbabwe and 40% in Zambia.
- **Zimbabwe's tourism receipts fell from $285M (2019) to $66M (2020).**
- **No country in this dataset has arrivals data after 2020,** so a recovery can't be shown.
- **Coverage is uneven.** Botswana has only 13 years of values, and five of the nine countries have no 2020 value.
""")
    st.caption("Arrivals are counted differently by country, so these are changes within each country, not comparisons of size.")
# ---- Tab 1: arrivals over time ----
with tab1:
    d = sub.dropna(subset=["arrivals"])
    log = st.checkbox("Log scale (helps when one country is much larger)")
    if d.empty:
        st.info("No arrivals data for this selection.")
    else:
        fig = px.line(
            d, x="year", y="arrivals", color="country", markers=True,
            log_y=log, labels={"arrivals": "Arrivals", "year": "Year"},
            title="International tourist arrivals",
        )
        st.plotly_chart(fig, use_container_width=True)
    last = ", ".join(
        f"{c}: {int(cov.loc[c, 'last_year'])}" for c in chosen if c in cov.index
    )
    st.caption(
        f"Last year with arrivals data: {last}. Lines stop where the data stops. "
        "Counting methods differ by country, so compare each line with itself."
    )

# ---- Tab 2: the 2020 shock, each country against its own 2019 ----
with tab2:
    st.markdown(
        f"Each country's arrivals as a percentage of its own **{BASE_YEAR}** level "
        f"(index {BASE_YEAR} = 100). Only countries with both {BASE_YEAR} and 2020 "
        "values can be shown."
    )
    two = (
        df[df["country"].isin(chosen) & df["year"].isin([BASE_YEAR, 2020])]
        .pivot(index="country", columns="year", values="arrivals")
        .rename(columns={BASE_YEAR: "arrivals_2019", 2020: "arrivals_2020"})
    )
    two.columns.name = None
    two["index_2020"] = two["arrivals_2020"] / two["arrivals_2019"] * 100
    two["fall_pct"] = 100 - two["index_2020"]

    shown = two.dropna(subset=["index_2020"]).reset_index()
    missing = [c for c in chosen if c not in set(shown["country"])]

    if shown.empty:
        st.info("None of the selected countries has both 2019 and 2020 values.")
    else:
        fig = px.bar(
            shown.sort_values("index_2020"), x="country", y="index_2020",
            text=shown.sort_values("index_2020")["index_2020"].round(0),
            labels={"index_2020": "2020 arrivals (2019 = 100)", "country": ""},
            title="2020 arrivals relative to 2019",
        )
        fig.add_hline(y=100, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(
            shown.rename(columns={
                "country": "Country", "arrivals_2019": "Arrivals 2019",
                "arrivals_2020": "Arrivals 2020", "index_2020": "Index (2019 = 100)",
                "fall_pct": "Fall (%)",
            }).round(1),
            use_container_width=True, hide_index=True,
        )
    if missing:
        st.caption(
            "No 2020 (or 2019) value, so not shown: " + ", ".join(missing)
            + ". The index is left blank rather than guessed."
        )

    idx = sub.dropna(subset=["arrivals_index"])
    if not idx.empty:
        fig2 = px.line(
            idx, x="year", y="arrivals_index", color="country", markers=True,
            labels={"arrivals_index": f"Index ({BASE_YEAR} = 100)", "year": "Year"},
            title=f"Arrivals index over time ({BASE_YEAR} = 100)",
        )
        fig2.add_hline(y=100, line_dash="dash")
        st.plotly_chart(fig2, use_container_width=True)

# ---- Tab 3: receipts ----
with tab3:
    measure = st.selectbox(
        "Measure", list(MEASURES), format_func=lambda k: MEASURES[k]
    )
    d = sub.dropna(subset=[measure])
    if d.empty:
        st.info("No data for this measure and selection.")
    else:
        fig = px.line(
            d, x="year", y=measure, color="country", markers=True,
            labels={measure: MEASURES[measure], "year": "Year"},
            title=MEASURES[measure],
        )
        st.plotly_chart(fig, use_container_width=True)
    no_data = [c for c in chosen if c not in set(d["country"])]
    if no_data:
        st.caption("No values in this range for: " + ", ".join(no_data))
    st.caption(
        "Receipts are in current US dollars (not adjusted for inflation). "
        "Receipts per arrival is a rough figure: the two series may not cover "
        "exactly the same visitors."
    )

# ---- Tab 4: where the data exists ----
with tab4:
    ind = st.selectbox(
        "Indicator", list(RAW_INDICATORS), format_func=lambda k: RAW_INDICATORS[k]
    )
    grid = (
        df.assign(has_value=df[ind].notna().astype(int))
        .pivot(index="country", columns="year", values="has_value")
    )
    fig = px.imshow(
        grid, aspect="auto", color_continuous_scale=[[0, "#d1d5db"], [1, "#2563eb"]],
        labels={"x": "Year", "y": ""},
        title=f"Where {RAW_INDICATORS[ind]} has a published value",
    )
    fig.update_coloraxes(showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Blue = value published. Grey = blank (no published value, not zero).")