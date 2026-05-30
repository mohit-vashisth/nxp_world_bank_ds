import streamlit as st
import pandas as pd
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from src.dashboard_utils import *
from src.plot_helpers import *

st.set_page_config(
    page_title="Life Expectancy Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
        .block-container { padding-top: 1rem; padding-bottom: 1rem; }
        h1, h2, h3 { margin-bottom: 0.25rem; }
    </style>
    """,
    unsafe_allow_html=True
)

@st.cache_data
def load_data():
    return load_master_dataset()

@st.cache_data
def load_tables():
    return load_bucket_tables()

master = load_data()
bucket_1960, bucket_2023, sankey_links = load_tables()

st.title("Life Expectancy Dashboard")
st.caption("Interactive analysis of life expectancy, death rate, fertility rate, income group, region, and gender gap.")

min_year, max_year = get_available_year_range(master)

all_countries = ["All"] + get_unique_values(master, "country_name")
all_income_groups = ["All"] + get_unique_values(master, "incomegroup")
all_regions = ["All"] + get_unique_values(master, "region")

with st.sidebar:
    st.header("Filters")

    selected_countries = st.multiselect(
        "Country",
        options=all_countries,
        default=["All"]
    )

    selected_income_groups = st.multiselect(
        "Income Group",
        options=all_income_groups,
        default=["All"]
    )

    selected_regions = st.multiselect(
        "Region",
        options=all_regions,
        default=["All"]
    )

    year_range = st.slider(
        "Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

filtered = filter_dataset(
    master,
    countries=selected_countries,
    income_groups=selected_income_groups,
    regions=selected_regions,
    year_range=year_range
)

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

kpis = compute_kpis(filtered)

st.subheader("Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(make_kpi_card("Average Life Expectancy", f"{kpis['avg_life_expectancy']:.2f}", " years"), unsafe_allow_html=True)

with col2:
    st.markdown(make_kpi_card("Average Fertility Rate", f"{kpis['avg_fertility_rate']:.2f}"), unsafe_allow_html=True)

with col3:
    st.markdown(make_kpi_card("Average Death Rate", f"{kpis['avg_death_rate']:.2f}"), unsafe_allow_html=True)

with col4:
    st.markdown(make_kpi_card("Average Gender Gap", f"{kpis['avg_gender_gap']:.2f}", " years"), unsafe_allow_html=True)

st.caption(f"Latest year in current filtered view: {kpis['latest_year']}")

st.divider()

# Trend chart section
st.subheader("Yearly Trends")
trend_df = prepare_trend_data(filtered)

fig_trend = plot_trend_line(trend_df)
st.plotly_chart(fig_trend, use_container_width=True)

st.divider()

# Country comparison
st.subheader("Country Comparison")

comparison_countries = st.multiselect(
    "Select up to 5 countries for comparison",
    options=get_unique_values(filtered, "country_name"),
    default=get_unique_values(filtered, "country_name")[:3]
)

comparison_countries = comparison_countries[:5]

country_compare_df = prepare_country_comparison(filtered, comparison_countries)

if not country_compare_df.empty:
    col_a, col_b = st.columns(2)

    with col_a:
        fig_le = plot_country_lines(
            country_compare_df,
            "life_expectancy_total",
            "Country-wise Life Expectancy Comparison"
        )
        st.plotly_chart(fig_le, use_container_width=True)

    with col_b:
        fig_gap = plot_country_lines(
            country_compare_df.assign(
                gender_gap_life_expectancy=country_compare_df["life_expectancy_female"] - country_compare_df["life_expectancy_male"]
            ),
            "gender_gap_life_expectancy",
            "Male-Female Life Expectancy Gap"
        )
        st.plotly_chart(fig_gap, use_container_width=True)
else:
    st.info("Select at least one country to see comparison charts.")

st.divider()

# Choropleth map
st.subheader("2023 World Map")
map_df = prepare_map_data(filtered, year=2023)

if not map_df.empty:
    fig_map = plot_map(map_df)
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.info("No 2023 map data available for the current filters.")

st.divider()

# Sankey
st.subheader("Bucket Transition Sankey")
if not sankey_links.empty:
    bucket_labels = [
        "Very high life expectancy",
        "High life expectancy",
        "Medium life expectancy",
        "Low life expectancy",
        "Very low life expectancy"
    ]
    fig_sankey = plot_sankey(sankey_links, bucket_labels)
    st.plotly_chart(fig_sankey, use_container_width=True)
else:
    st.info("Sankey data not found. Make sure bucket tables were saved during visualization stage.")

st.divider()

# Ranking table + summary
st.subheader("Ranking Table and Summary")

rank_year = st.selectbox(
    "Ranking year",
    options=sorted(filtered["year"].dropna().astype(int).unique().tolist()),
    index=max(0, len(sorted(filtered["year"].dropna().astype(int).unique().tolist())) - 1)
)

ranking_table = get_ranking_table(filtered, year=rank_year, top_n=15) #type: ignore

col_rank1, col_rank2 = st.columns([2, 1])

with col_rank1:
    st.dataframe(ranking_table, use_container_width=True)

with col_rank2:
    st.markdown("### Quick Summary")
    st.write(f"Countries shown: {filtered['country_name'].nunique()}")
    st.write(f"Income groups shown: {filtered['incomegroup'].nunique()}")
    st.write(f"Regions shown: {filtered['region'].nunique()}")
    st.write(f"Years shown: {filtered['year'].min()} to {filtered['year'].max()}")

st.divider()

# CSV download
st.subheader("Download Current View")

csv_data = download_csv_link(filtered)

st.download_button(
    label="Download filtered data as CSV",
    data=csv_data,
    file_name="filtered_master_dataset.csv",
    mime="text/csv"
)

st.divider()

st.caption("Dashboard built with Streamlit + Plotly.")