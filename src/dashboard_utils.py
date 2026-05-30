from pathlib import Path
import pandas as pd
import numpy as np
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

FINAL_DIR = ROOT_DIR / "data" / "processed" / "final"
TABLES_DIR = ROOT_DIR / "outputs" / "tables"

@pd.api.extensions.register_dataframe_accessor("clean")
class CleanAccessor:
    pass


def load_master_dataset():
    parquet_path = FINAL_DIR / "master_feature_engineered.parquet"
    csv_path = FINAL_DIR / "master_feature_engineered.csv"

    if parquet_path.exists():
        df = pd.read_parquet(parquet_path)
    elif csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        raise FileNotFoundError("Master feature engineered dataset not found.")

    df = df.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace(r"[^a-z0-9_]", "", regex=True)
    )

    for col in ["country_name", "country_code", "region", "incomegroup"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    if "year" in df.columns:
        df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")

    return df.sort_values(["country_code", "year"]).reset_index(drop=True)


def get_available_year_range(df):
    return int(df["year"].min()), int(df["year"].max())


def get_unique_values(df, col_name):
    if col_name not in df.columns:
        return []
    values = df[col_name].dropna().astype(str).unique().tolist()
    values.sort()
    return values


def filter_dataset(df, countries=None, income_groups=None, regions=None, year_range=None):
    temp = df.copy()

    if countries and "All" not in countries:
        temp = temp[temp["country_name"].isin(countries)]

    if income_groups and "All" not in income_groups:
        temp = temp[temp["incomegroup"].isin(income_groups)]

    if regions and "All" not in regions:
        temp = temp[temp["region"].isin(regions)]

    if year_range is not None:
        start_year, end_year = year_range
        temp = temp[(temp["year"] >= start_year) & (temp["year"] <= end_year)]

    return temp.copy()


def compute_kpis(df):
    latest_year = int(df["year"].max()) if df["year"].notna().any() else None
    latest = df[df["year"] == latest_year].copy() if latest_year is not None else df.copy()

    kpis = {
        "latest_year": latest_year,
        "avg_life_expectancy": round(latest["life_expectancy_total"].mean(), 2) if "life_expectancy_total" in latest else np.nan,
        "avg_fertility_rate": round(latest["fertility_rate"].mean(), 2) if "fertility_rate" in latest else np.nan,
        "avg_death_rate": round(latest["death_rate"].mean(), 2) if "death_rate" in latest else np.nan,
        "avg_gender_gap": round(latest["gender_gap_life_expectancy"].mean(), 2) if "gender_gap_life_expectancy" in latest else np.nan,
    }
    return kpis


def prepare_trend_data(df):
    cols = [
        "life_expectancy_total",
        "death_rate",
        "fertility_rate",
        "gender_gap_life_expectancy"
    ]
    cols = [c for c in cols if c in df.columns]

    trend = (
        df.groupby("year", as_index=False)[cols]
        .mean()
        .sort_values("year")
    )
    return trend


def prepare_country_comparison(df, countries):
    temp = df[df["country_name"].isin(countries)].copy()
    return temp


def prepare_map_data(df, year=2023):
    temp = df[df["year"] == year].copy()
    temp = temp[temp["country_code"].notna()]
    temp = temp[temp["life_expectancy_total"].notna()]
    temp["country_code"] = temp["country_code"].astype(str).str.upper().str.strip()
    temp = temp[temp["country_code"].str.len() == 3]
    return temp


def load_bucket_tables():
    bucket_1960_path = TABLES_DIR / "bucket_1960_table.csv"
    bucket_2023_path = TABLES_DIR / "bucket_2023_table.csv"
    sankey_links_path = TABLES_DIR / "sankey_links_1960_2023.csv"

    bucket_1960 = pd.read_csv(bucket_1960_path) if bucket_1960_path.exists() else pd.DataFrame()
    bucket_2023 = pd.read_csv(bucket_2023_path) if bucket_2023_path.exists() else pd.DataFrame()
    sankey_links = pd.read_csv(sankey_links_path) if sankey_links_path.exists() else pd.DataFrame()

    return bucket_1960, bucket_2023, sankey_links


def get_ranking_table(df, year=2023, top_n=20):
    temp = df[df["year"] == year].copy()
    temp = temp[temp["life_expectancy_total"].notna()]
    temp = temp.sort_values("life_expectancy_total", ascending=False)
    temp["rank"] = range(1, len(temp) + 1)
    return temp[["rank", "country_name", "country_code", "region", "incomegroup", "life_expectancy_total"]].head(top_n)


def download_csv_link(df):
    return df.to_csv(index=False).encode("utf-8")