import plotly.express as px
import plotly.graph_objects as go


def make_kpi_card(label, value, suffix=""):
    return f"""
    <div style="
        background:#f8f9fa;
        padding:18px;
        border-radius:16px;
        border:1px solid #e5e7eb;
        text-align:center;
    ">
        <div style="font-size:14px; color:#6b7280;">{label}</div>
        <div style="font-size:28px; font-weight:700; color:#111827;">
            {value}{suffix}
        </div>
    </div>
    """


def plot_trend_line(trend_df):
    value_cols = [c for c in trend_df.columns if c != "year"]

    long_df = trend_df.melt(
        id_vars="year",
        value_vars=value_cols,
        var_name="metric",
        value_name="value"
    )

    fig = px.line(
        long_df,
        x="year",
        y="value",
        color="metric",
        markers=True,
        template="plotly_white",
        title="Yearly Trends"
    )
    fig.update_layout(title_x=0.5, hovermode="x unified")
    return fig


def plot_country_lines(df, metric_col, title):
    fig = px.line(
        df,
        x="year",
        y=metric_col,
        color="country_name",
        markers=True,
        template="plotly_white",
        title=title,
        labels={"year": "Year", metric_col: metric_col.replace("_", " ").title(), "country_name": "Country"}
    )
    fig.update_layout(title_x=0.5, hovermode="x unified")
    return fig


def plot_map(map_df):
    fig = px.choropleth(
        map_df,
        locations="country_code",
        locationmode="ISO-3",
        color="life_expectancy_total",
        hover_name="country_name",
        hover_data={
            "country_code": True,
            "region": True,
            "incomegroup": True,
            "life_expectancy_total": ":.2f",
            "year": False
        },
        color_continuous_scale="Viridis",
        template="plotly_white",
        title="Life Expectancy at Birth in 2023"
    )
    fig.update_geos(showcoastlines=True, coastlinecolor="gray", showframe=False, projection_type="natural earth")
    fig.update_layout(title_x=0.5)
    return fig


def plot_sankey(sankey_links, bucket_labels):
    node_labels = [f"{b} (1960)" for b in bucket_labels] + [f"{b} (2023)" for b in bucket_labels]
    node_index = {label: i for i, label in enumerate(node_labels)}

    sankey_links = sankey_links.copy()
    sankey_links["source_label"] = sankey_links["bucket_1960"].map(lambda x: f"{x} (1960)")
    sankey_links["target_label"] = sankey_links["bucket_2023"].map(lambda x: f"{x} (2023)")
    sankey_links["source"] = sankey_links["source_label"].map(node_index)
    sankey_links["target"] = sankey_links["target_label"].map(node_index)

    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=20,
                    thickness=18,
                    line=dict(color="black", width=0.5),
                    label=node_labels
                ),
                link=dict(
                    source=sankey_links["source"],
                    target=sankey_links["target"],
                    value=sankey_links["count"],
                    color="rgba(31, 119, 180, 0.35)"
                )
            )
        ]
    )

    fig.update_layout(
        title_text="Country Transitions from 1960 Buckets to 2023 Buckets",
        title_x=0.5,
        template="plotly_white",
        font_size=12
    )
    return fig