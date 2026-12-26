"""Logistics Risk Monitoring — Streamlit frontend.

Uses the existing read-only backend and saved model. No data or model changes.
"""
import json
import logging
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from fastapi import HTTPException

from cloud_bootstrap import prepare_cloud_files

st.set_page_config(
    page_title="Logistics Risk Monitoring",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Complement .streamlit/config.toml with dashboard-specific styling.
st.markdown("""
<style>
:root {
    --app-bg: #080F1D;
    --panel: #111D2E;
    --panel-raised: #15243A;
    --border: #283A53;
    --text: #E7EDF6;
    --muted: #9EACC2;
    --accent: #56CCF2;
}
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: var(--app-bg);
    color: var(--text);
    font-family: "Times New Roman", Times, serif;
}
[data-testid="stHeader"] { background: rgba(8,15,29,0.94); }
[data-testid="stSidebar"] {
    background: #0D1728;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] > div { padding-top: 0.9rem; }
.block-container {
    max-width: 1560px;
    padding: 2.4rem 2.3rem 2.2rem;
}
h1, h2, h3, h4, h5, h6 {
    font-family: "Times New Roman", Times, serif !important;
    color: #F2F6FC !important;
    letter-spacing: -0.025em;
}
h1 { font-size: clamp(1.9rem, 3vw, 2.75rem) !important; }
h2 { font-size: 1.55rem !important; }
h3 { font-size: 1.25rem !important; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p,
[data-testid="stMetricLabel"] p,
[data-testid="stRadio"] label p {
    font-family: "Times New Roman", Times, serif !important;
}
[data-testid="stCaptionContainer"] p { color: var(--muted); }
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #152741 0%, #111D2E 100%);
    border: 1px solid #2D425F;
    border-radius: 12px;
    padding: 1rem 1.1rem;
    min-height: 117px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.15);
}
[data-testid="stMetricLabel"] p { color: #A9BCD3 !important; }
[data-testid="stMetricValue"] {
    color: #83D8FA !important;
    font-family: "Times New Roman", Times, serif !important;
    font-size: clamp(1.55rem, 2.4vw, 2.2rem) !important;
    font-weight: 700;
}
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stContainer"] {
    border-color: var(--border);
    border-radius: 12px;
}
[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: var(--panel);
    border-radius: 12px;
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 9px;
    overflow: hidden;
}
[data-testid="stForm"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem;
}
[data-testid="stButton"] button,
[data-testid="stDownloadButton"] button,
[data-testid="stFormSubmitButton"] button {
    border-radius: 8px;
    border: 1px solid #355473;
    font-family: "Times New Roman", Times, serif !important;
    font-weight: 700;
    min-height: 2.5rem;
}
[data-testid="stButton"] button:hover,
[data-testid="stDownloadButton"] button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    border-color: var(--accent);
    color: #A6EAFF;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.5rem 0.45rem;
    border-radius: 8px;
    transition: background-color 0.15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #1A2B44;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #203A55;
    border-left: 3px solid var(--accent);
    color: #E9F7FF;
}
[data-testid="stVegaLiteChart"] {
    border-radius: 10px;
    overflow: hidden;
}
hr { border-color: var(--border) !important; }
@media (max-width: 700px) {
    .block-container { padding: 1.8rem 1rem; }
    [data-testid="stMetric"] { min-height: 95px; padding: 0.8rem; }
}
</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
LOGGER = logging.getLogger(__name__)

# Cloud files are unpacked before importing the backend.
try:
    prepare_cloud_files()
    from backend.main import (
        get_summary,
        get_dataco_records,
        get_source_records,
        investigate_dataco,
        get_model_performance
    )
except Exception:
    LOGGER.exception("Application startup failed")
    st.error("The backend or deployment files could not be loaded. Check the application logs.")
    st.stop()

SOURCE_NAMES = {
    "primary_logistics": "Dynamic Supply Chain",
    "dataco_order_items": "DataCo Supply Chain",
    "truck_mobility": "DT-CARGO",
    "cold_chain_readings": "Cold Chain",
    "dpf_observations": "DPF Operational Data"
}
SOURCE_SLUGS = {
    "Dynamic Supply Chain": "primary",
    "DataCo Supply Chain": "dataco",
    "DT-CARGO": "truck",
    "Cold Chain": "cold-chain",
    "DPF Operational Data": "dpf"
}
SOURCE_DESCRIPTIONS = {
    "primary": "Historical logistics conditions, recorded risk and operational indicators.",
    "dataco": "Historical order items, shipping information and delivery outcomes.",
    "truck": "Research truck movement, speed, distance and vehicle information.",
    "cold-chain": "Temperature and humidity readings from research refrigerators.",
    "dpf": "Operational fuel and efficiency-related research measurements."
}
PAGES = [
    "Overview", "Risk Analytics", "Data Explorer", "Data Quality",
    "Incident Investigation", "Model Performance", "System Information"
]
RISK_COLORS = {
    "High Risk": "#F87171",
    "Moderate Risk": "#FBBF24",
    "Low Risk": "#4ADE80"
}
DELIVERY_COLORS = {"Late": "#F87171", "Non-Late": "#4ADE80"}
PALETTE = ["#56CCF2", "#8B9CF8", "#2DD4BF", "#FBBF24", "#C084FC"]
METRIC_LABELS = {
    "accuracy": "Accuracy", "balanced_accuracy": "Balanced accuracy",
    "precision": "Precision", "recall": "Recall",
    "f1": "F1 score", "roc_auc": "ROC-AUC"
}
FONT = "Times New Roman"
CHART_BG = "#111D2E"


@st.cache_data(ttl=60, show_spinner=False)
def load_summary():
    return get_summary()


@st.cache_data(ttl=60, show_spinner=False)
def load_model_performance():
    return get_model_performance()


def format_number(value):
    return f"{int(value):,}"


def percentage(value, total):
    return value / total if total else 0.0


def page_header(title, description):
    st.title(title)
    st.caption(description)


def navigate(page):
    st.session_state["active_page"] = page


def investigate_item(item_id):
    st.session_state["investigation_item_id"] = int(item_id)
    st.session_state["pending_investigation"] = True
    navigate("Incident Investigation")


def show_error(error):
    if isinstance(error, HTTPException):
        st.error(str(error.detail))
    else:
        LOGGER.exception("Dashboard operation failed")
        st.error("Unable to complete this request. Please retry or check the application logs.")


def themed_chart(chart):
    """Use an explicit dark Vega-Lite theme and readable labels."""
    return (
        chart.configure(
            background=CHART_BG, font=FONT, padding=12
        )
        .configure_view(stroke=None)
        .configure_axis(
            labelColor="#C6D2E4", titleColor="#E7EDF6",
            gridColor="#28384E", domainColor="#40536D",
            tickColor="#40536D", labelFont=FONT, titleFont=FONT,
            labelFontSize=12, titleFontSize=13
        )
        .configure_legend(
            labelColor="#D5DEEC", titleColor="#E7EDF6",
            labelFont=FONT, titleFont=FONT, labelFontSize=12,
            titleFontSize=13, orient="bottom", symbolSize=110
        )
        .configure_title(
            color="#E7EDF6", font=FONT, fontSize=15
        )
    )


def render_chart(chart):
    st.altair_chart(themed_chart(chart), theme=None)


def risk_charts(risk_data, delivery_data, key):
    """Interactive donut and bars. Share mode uses the full source denominator."""
    mode = st.radio(
        "Chart values", ["Record counts", "Percentage share"],
        horizontal=True, key=f"{key}_chart_mode"
    )
    risk = risk_data.copy()
    delivery = delivery_data.copy()
    risk["Share"] = risk["records"] / max(1, risk["records"].sum())
    delivery["Share"] = delivery["records"] / max(1, delivery["records"].sum())
    by_share = mode == "Percentage share"
    metric = "Share" if by_share else "records"
    value_format = ".1%" if by_share else ",.0f"

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("Logistics Risk Distribution")
            choice = alt.selection_point(
                name="risk_pick", fields=["risk_classification"],
                on="click", clear="dblclick"
            )
            arcs = (
                alt.Chart(risk)
                .mark_arc(innerRadius=72, outerRadius=112, cornerRadius=3, padAngle=0.025)
                .encode(
                    theta=alt.Theta(f"{metric}:Q"),
                    color=alt.Color(
                        "risk_classification:N",
                        scale=alt.Scale(
                            domain=list(RISK_COLORS), range=list(RISK_COLORS.values())
                        ),
                        legend=alt.Legend(title=None)
                    ),
                    opacity=alt.condition(choice, alt.value(1), alt.value(0.24)),
                    tooltip=[
                        alt.Tooltip("risk_classification:N", title="Risk"),
                        alt.Tooltip("records:Q", title="Records", format=",.0f"),
                        alt.Tooltip("Share:Q", title="Share", format=".1%")
                    ]
                ).add_params(choice)
            )
            center_data = pd.DataFrame({
                "Total": [format_number(risk["records"].sum())], "Label": ["records"]
            })
            center = alt.Chart(center_data).mark_text(
                color="#F0F6FF", size=24, font=FONT, fontWeight="bold", dy=-8
            ).encode(text="Total:N")
            center_label = alt.Chart(center_data).mark_text(
                color="#A9BCD3", size=12, font=FONT, dy=15
            ).encode(text="Label:N")
            render_chart((arcs + center + center_label).properties(height=290))
            st.caption("Click a risk category to highlight it. Double-click to reset.")

    with right:
        with st.container(border=True):
            st.subheader("Delivery Delay Distribution")
            choice = alt.selection_point(
                name="delivery_pick", fields=["Delivery Status"],
                on="click", clear="dblclick"
            )
            bars = (
                alt.Chart(delivery)
                .mark_bar(cornerRadiusEnd=5, size=68)
                .encode(
                    x=alt.X("Delivery Status:N", title=None, sort=["Late", "Non-Late"],
                            axis=alt.Axis(labelAngle=0)),
                    y=alt.Y(
                        f"{metric}:Q", title="Share of eligible items" if by_share else "Order items",
                        axis=alt.Axis(format=value_format),
                        scale=alt.Scale(domain=[0, 1]) if by_share else alt.Scale(zero=True)
                    ),
                    color=alt.Color(
                        "Delivery Status:N",
                        scale=alt.Scale(domain=list(DELIVERY_COLORS),
                                        range=list(DELIVERY_COLORS.values())),
                        legend=None
                    ),
                    opacity=alt.condition(choice, alt.value(1), alt.value(0.26)),
                    tooltip=[
                        "Delivery Status:N",
                        alt.Tooltip("records:Q", format=",.0f", title="Order items"),
                        alt.Tooltip("Share:Q", format=".1%", title="Share")
                    ]
                ).add_params(choice).properties(height=275)
            )
            render_chart(bars)
            st.caption("Historical DataCo delivery outcomes. Click a bar to highlight it.")


def source_chart(data):
    selection = alt.selection_point(
        name="source_pick", fields=["Dataset"], on="click", clear="dblclick"
    )
    chart = (
        alt.Chart(data).mark_bar(cornerRadiusEnd=4, size=21)
        .encode(
            x=alt.X("Records:Q", title="Observations", axis=alt.Axis(format="~s")),
            y=alt.Y("Dataset:N", sort="-x", title=None,
                    axis=alt.Axis(labelLimit=250)),
            color=alt.Color("Dataset:N", scale=alt.Scale(range=PALETTE), legend=None),
            opacity=alt.condition(selection, alt.value(1), alt.value(0.24)),
            tooltip=["Dataset:N", alt.Tooltip("Records:Q", format=",.0f")]
        ).add_params(selection).properties(height=230)
    )
    render_chart(chart)


def filter_current_page(records, query):
    query = query.strip()
    if not query or records.empty:
        return records
    mask = pd.Series(False, index=records.index)
    for column in records.columns:
        mask |= records[column].astype("string").str.contains(
            query, case=False, regex=False, na=False
        )
    return records.loc[mask]


def move_page(key, delta, max_pages):
    current = int(st.session_state.get(key, 1))
    st.session_state[key] = max(1, min(max_pages, current + delta))


# Load only database summaries; model reports are loaded on their own page.
try:
    summary = load_summary()
except Exception as error:
    show_error(error)
    st.stop()

source_data = pd.DataFrame([
    {"Dataset": SOURCE_NAMES.get(name, name), "Records": count}
    for name, count in summary["source_counts"].items()
])
risk_data = pd.DataFrame(summary["risk_distribution"])
delivery_data = pd.DataFrame(summary["delivery_distribution"])
delivery_data["Delivery Status"] = delivery_data["late_delivery_risk"].map(
    {0: "Non-Late", 1: "Late"}
)
high_risk = int(risk_data.loc[risk_data["risk_classification"] == "High Risk", "records"].sum())
late_records = int(delivery_data.loc[delivery_data["late_delivery_risk"] == 1, "records"].sum())
eligible_records = int(delivery_data["records"].sum())
primary_total = int(summary["source_counts"]["primary_logistics"])
total_dataco = int(summary["source_counts"]["dataco_order_items"])
total_tracks = int(summary["source_counts"]["truck_mobility"])
valid_tracks = int(summary["valid_truck_tracks"])

# Sidebar and navigation.
with st.sidebar:
    st.title("🚚 Logistics Risk")
    st.caption("Risk monitoring & incident investigation")
    page = st.radio("Navigation", PAGES, key="active_page", label_visibility="collapsed")
    st.divider()
    st.success("Database connected")
    st.metric("Integrated sources", summary["total_sources"])
    if st.button("Refresh dashboard", width="stretch"):
        load_summary.clear()
        load_model_performance.clear()
        st.rerun()
    st.caption("Historical decision support • not live vehicle tracking")


# ==================================================
# 1 — OVERVIEW
# ==================================================
if page == "Overview":
    page_header(
        "Logistics Risk Monitoring",
        "AI-assisted supply chain analytics and evidence-based investigation"
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total observations", format_number(summary["total_records"]))
    c2.metric("Data sources", summary["total_sources"])
    c3.metric("Historical high risk", format_number(high_risk),
              help=f"{percentage(high_risk, primary_total):.1%} of primary logistics records")
    c4.metric("Late delivery records", format_number(late_records),
              help=f"{percentage(late_records, eligible_records):.1%} of eligible DataCo items")

    risk_charts(risk_data, delivery_data, "overview")

    st.subheader("Operational summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("Eligible delivery records", format_number(eligible_records))
    c2.metric("Valid truck tracks", format_number(valid_tracks))
    c3.metric("Cold-chain readings", format_number(summary["source_counts"]["cold_chain_readings"]))

    with st.container(border=True):
        st.subheader("Integrated data sources")
        left, right = st.columns([1.1, 1.5])
        with left:
            st.dataframe(source_data, hide_index=True, width="stretch")
        with right:
            source_chart(source_data)

    actions = st.columns(3)
    actions[0].button("Explore datasets", on_click=navigate, args=("Data Explorer",), width="stretch")
    actions[1].button("Investigate an order", on_click=navigate, args=("Incident Investigation",),
                      type="primary", width="stretch")
    actions[2].button("View model performance", on_click=navigate, args=("Model Performance",),
                      width="stretch")
    st.info("Five independent historical datasets share a database. Vehicle and shipment identities "
            "are not assumed to match across sources.")


# ==================================================
# 2 — RISK ANALYTICS
# ==================================================
elif page == "Risk Analytics":
    page_header("Risk Analytics", "Explore recorded risk classifications and delivery outcomes.")
    c1, c2, c3 = st.columns(3)
    c1.metric("High risk rate", f"{percentage(high_risk, primary_total):.2%}")
    c2.metric("Late delivery rate", f"{percentage(late_records, eligible_records):.2%}")
    c3.metric("Non-late delivery rate",
              f"{percentage(eligible_records - late_records, eligible_records):.2%}")

    risk_charts(risk_data, delivery_data, "analytics")

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("Risk distribution details")
            table = risk_data.copy()
            table["Share"] = table["records"].apply(lambda n: percentage(n, primary_total))
            table["Share"] = table["Share"].map(lambda n: f"{n:.2%}")
            st.dataframe(table.rename(columns={"risk_classification": "Risk", "records": "Records"}),
                         hide_index=True, width="stretch")
    with right:
        with st.container(border=True):
            st.subheader("Delivery distribution details")
            table = delivery_data[["Delivery Status", "records"]].copy()
            table["Share"] = table["records"].apply(lambda n: percentage(n, eligible_records))
            table["Share"] = table["Share"].map(lambda n: f"{n:.2%}")
            st.dataframe(table.rename(columns={"records": "Records"}),
                         hide_index=True, width="stretch")

    with st.container(border=True):
        st.subheader("Dataset contribution")
        source_chart(source_data)


# ==================================================
# 3 — DATA EXPLORER
# ==================================================
elif page == "Data Explorer":
    page_header("Dataset Explorer", "Browse, search, and export the historical records.")
    left, right = st.columns([2, 1])
    with left:
        selected_source = st.selectbox("Dataset", list(SOURCE_SLUGS), key="explorer_source")
    source = SOURCE_SLUGS[selected_source]
    with right:
        limit = st.selectbox("Records per page", [10, 25, 50, 100], index=1,
                             key="explorer_limit")
    st.caption(SOURCE_DESCRIPTIONS[source])
    totals = {
        "primary": primary_total,
        "dataco": eligible_records,
        "truck": total_tracks,
        "cold-chain": summary["source_counts"]["cold_chain_readings"],
        "dpf": summary["source_counts"]["dpf_observations"]
    }
    total_records = int(totals[source])
    total_pages = max(1, (total_records + limit - 1) // limit)
    page_key = f"page_{source}_{limit}"
    if page_key not in st.session_state:
        st.session_state[page_key] = 1
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1:
        st.button("‹ Previous", disabled=st.session_state[page_key] <= 1,
                  on_click=move_page, args=(page_key, -1, total_pages), width="stretch")
    with c2:
        page_number = st.number_input("Page", min_value=1, max_value=total_pages,
                                     step=1, key=page_key)
    with c3:
        st.button("Next ›", disabled=st.session_state[page_key] >= total_pages,
                  on_click=move_page, args=(page_key, 1, total_pages), width="stretch")
    offset = (int(page_number) - 1) * limit

    try:
        if source == "dataco":
            result = get_dataco_records(limit=limit, offset=offset)
        else:
            result = get_source_records(source=source, limit=limit, offset=offset)
        records = pd.DataFrame(result["records"])
        if records.empty:
            st.info("No records returned on this page.")
        else:
            query = st.text_input(
                "Search current page", placeholder="Search any returned field…",
                key=f"search_{source}_{limit}"
            )
            filtered = filter_current_page(records, query)
            with st.expander("Choose visible columns"):
                visible = st.multiselect(
                    "Columns", list(records.columns), default=list(records.columns),
                    key=f"columns_{source}"
                )
            c1, c2, c3 = st.columns(3)
            c1.metric("Available records", format_number(total_records))
            c2.metric("Matching rows on page", len(filtered))
            c3.metric("Visible columns", len(visible))
            st.caption(
                f"Page {page_number:,} of {total_pages:,} · "
                f"Showing {len(filtered):,} of {len(records):,} returned rows. "
                "Search applies to the current page only."
            )
            if source == "dataco":
                st.caption("DataCo explorer contains eligible non-canceled deliveries.")
            if not visible:
                st.info("Choose at least one visible column.")
            elif filtered.empty:
                st.info("No rows match this search. Try clearing the search or changing the page.")
            else:
                view = filtered[visible]
                st.dataframe(view, hide_index=True, width="stretch", height=420)
                st.download_button(
                    "Download displayed rows (CSV)", view.to_csv(index=False),
                    file_name=f"{source}_page_{page_number}.csv", mime="text/csv"
                )
            if source == "dataco" and "order_item_id" in filtered.columns and not filtered.empty:
                item_ids = sorted({int(value) for value in filtered["order_item_id"].dropna()})
                if item_ids:
                    st.subheader("Investigate a displayed order")
                    chosen_id = st.selectbox("Order item ID", item_ids,
                                             key=f"explore_item_{source}_{limit}_{page_number}")
                    st.button("Open incident investigation", type="primary",
                              on_click=investigate_item, args=(chosen_id,))
    except Exception as error:
        show_error(error)


# ==================================================
# 4 — DATA QUALITY
# ==================================================
elif page == "Data Quality":
    page_header("Data Quality & Validation", "Understand data eligibility and why records are excluded.")
    excluded_deliveries = total_dataco - eligible_records
    excluded_tracks = total_tracks - valid_tracks
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("DataCo delivery validation")
            st.metric("Total order items", format_number(total_dataco))
            c1, c2 = st.columns(2)
            c1.metric("Eligible", format_number(eligible_records))
            c2.metric("Excluded", format_number(excluded_deliveries))
            rate = percentage(eligible_records, total_dataco)
            st.progress(rate, text=f"{rate:.2%} eligible for delay analysis")
            st.caption("Canceled deliveries are excluded from delay analysis.")
    with right:
        with st.container(border=True):
            st.subheader("Truck mobility validation")
            st.metric("Total truck tracks", format_number(total_tracks))
            c1, c2 = st.columns(2)
            c1.metric("Valid tracks", format_number(valid_tracks))
            c2.metric("Excluded tracks", format_number(excluded_tracks))
            rate = percentage(valid_tracks, total_tracks)
            st.progress(rate, text=f"{rate:.2%} eligible for speed analysis")
            st.caption("Records failing speed or measurement validation are excluded from speed analysis.")

    with st.container(border=True):
        st.subheader("Validation comparison")
        quality = pd.DataFrame({
            "Dataset": ["DataCo", "DT-CARGO"],
            "Eligible": [eligible_records, valid_tracks],
            "Excluded": [excluded_deliveries, excluded_tracks]
        })
        st.caption("Percentage share compares eligibility fairly even though the datasets have different sizes.")
        mode = st.radio("Chart values", ["Percentage share", "Record counts"],
                        horizontal=True, key="quality_mode")
        long = quality.melt(id_vars="Dataset", var_name="Status", value_name="Records")
        long["Share"] = long["Records"] / long.groupby("Dataset")["Records"].transform("sum")
        metric = "Share" if mode == "Percentage share" else "Records"
        long["Sort order"] = long["Status"].map({"Eligible": 0, "Excluded": 1})
        long["Label"] = long.apply(
            lambda row: f"{row['Share']:.1%}" if metric == "Share"
            else format_number(row["Records"]), axis=1
        )
        # Center each label in its stacked bar segment; omit very narrow labels.
        long = long.sort_values(["Dataset", "Sort order"])
        long["Start"] = long.groupby("Dataset")[metric].cumsum() - long[metric]
        long["End"] = long["Start"] + long[metric]
        long["Center"] = (long["Start"] + long["End"]) / 2
        scale = alt.Scale(domain=[0, 1]) if metric == "Share" else alt.Scale(zero=True)
        base = alt.Chart(long).encode(
            y=alt.Y("Dataset:N", title=None, sort=["DataCo", "DT-CARGO"])
        )
        bars = base.mark_bar(size=43, cornerRadius=4).encode(
            x=alt.X("Start:Q", title="Percentage of dataset" if metric == "Share" else "Records",
                    scale=scale, axis=alt.Axis(format=".0%" if metric == "Share" else "~s")),
            x2="End:Q",
            color=alt.Color("Status:N",
                            scale=alt.Scale(domain=["Eligible", "Excluded"],
                                            range=["#2DD4BF", "#F59E0B"]),
                            legend=alt.Legend(title=None)),
            tooltip=["Dataset:N", "Status:N", alt.Tooltip("Records:Q", format=",.0f"),
                     alt.Tooltip("Share:Q", format=".2%")]
        )
        # A 4.3% segment is too narrow for an inline label; the table shows its exact value.
        labels = base.transform_filter(alt.datum.Share >= 0.09).mark_text(
            font=FONT, fontWeight="bold", color="#081320", fontSize=15
        ).encode(x=alt.X("Center:Q", scale=scale), text="Label:N")
        render_chart((bars + labels).properties(height=150))
        quality["Eligible share"] = (quality["Eligible"] / (quality["Eligible"] + quality["Excluded"])).map(
            lambda value: f"{value:.2%}"
        )
        quality["Excluded share"] = (quality["Excluded"] / (quality["Eligible"] + quality["Excluded"])).map(
            lambda value: f"{value:.2%}"
        )
        st.dataframe(quality, hide_index=True, width="stretch")
    st.info("Excluded records remain stored for traceability.")
    with st.expander("Validation checks", expanded=True):
        st.markdown("""
- Missing values and duplicate records
- Timestamp and GPS coordinate validation
- Delivery label and vehicle identifier validation
- Speed consistency and measurement validation
- Target leakage prevention and chronological data splitting
""")


# ==================================================
# 5 — INCIDENT INVESTIGATION
# ==================================================
elif page == "Incident Investigation":
    page_header("Incident Investigation",
                "Retrieve historical evidence and compare actual outcomes with ML predictions.")
    if "investigation_item_id" not in st.session_state:
        st.session_state["investigation_item_id"] = 167580
    quick = st.columns([2, 1])
    with quick[0]:
        example = st.selectbox(
            "Example order item",
            [167580, 5, 167587, 167589],
            help="Choose a known historical example or enter any eligible order item below."
        )
    with quick[1]:
        st.button("Investigate example", on_click=investigate_item, args=(example,),
                  width="stretch")

    with st.form("investigation_form"):
        item_id = st.number_input("Order item ID", min_value=1, step=1,
                                  key="investigation_item_id")
        submitted = st.form_submit_button("Investigate order", type="primary", width="stretch")

    auto_run = st.session_state.pop("pending_investigation", False)
    if submitted or auto_run:
        st.session_state.pop("investigation_result", None)
        try:
            with st.spinner("Retrieving evidence and model assessment…"):
                st.session_state["investigation_result"] = investigate_dataco(int(item_id))
        except Exception as error:
            show_error(error)

    result = st.session_state.get("investigation_result")
    if not result:
        st.info("Select an example or enter an order item ID to start.")
    else:
        observed = result["observed_record"]
        prediction = result["model_prediction"]
        probability = float(prediction["predicted_delay_probability"])
        st.caption(f"Results for order item {observed['order_item_id']:,}")
        if int(item_id) != int(observed["order_item_id"]):
            st.info("These are the previous investigation results. Submit the new ID to update them.")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Scheduled shipping", f"{observed['days_for_shipment_scheduled']} days")
        c2.metric("Actual shipping", f"{observed['days_for_shipping_real']} days")
        c3.metric("Shipping deviation", f"{result['shipping_deviation_days']} days")
        c4.metric("Estimated delay probability", f"{probability:.1%}")

        left, right = st.columns(2)
        with left:
            with st.container(border=True):
                st.subheader("Observed evidence")
                evidence = {
                    "Source": result["source"],
                    "Order ID": observed["order_id"],
                    "Order item ID": observed["order_item_id"],
                    "Order date": observed["order_datetime"],
                    "Country": observed["order_country"],
                    "Shipping mode": observed["shipping_mode"],
                    "Scheduled shipping": f"{observed['days_for_shipment_scheduled']} days",
                    "Actual shipping": f"{observed['days_for_shipping_real']} days",
                    "Actual delivery status": observed["delivery_status"]
                }
                for label, value in evidence.items():
                    st.write(f"**{label}:** {value}")
        with right:
            with st.container(border=True):
                st.subheader("Machine learning assessment")
                st.write(f"**Model:** {prediction['model']}")
                st.progress(probability, text=f"Estimated delay probability: {probability:.1%}")
                st.write(f"**Classification threshold:** {prediction['threshold']}")
                if prediction["predicted_late_delivery"] == 1:
                    st.error("Predicted late delivery")
                else:
                    st.success("Predicted non-late delivery")
                st.write(f"**Actual status:** {observed['delivery_status']}")
                st.write(f"**Assessment:** {result['prediction_assessment']}")
                held_out = "Yes" if prediction["held_out_test_record"] else "No"
                st.write(f"**Held-out test record:** {held_out}")
                st.caption("Probability is a model estimate, not a guaranteed outcome.")

        with st.container(border=True):
            st.subheader("Shipping duration comparison")
            duration = pd.DataFrame({
                "Duration": ["Scheduled", "Actual"],
                "Days": [observed["days_for_shipment_scheduled"], observed["days_for_shipping_real"]]
            })
            chart = alt.Chart(duration).mark_bar(cornerRadiusEnd=4, size=60).encode(
                x=alt.X("Duration:N", title=None, sort=["Scheduled", "Actual"],
                        axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Days:Q", title="Shipping days"),
                color=alt.Color("Duration:N",
                                scale=alt.Scale(domain=["Scheduled", "Actual"],
                                                range=["#56CCF2", "#FBBF24"]), legend=None),
                tooltip=["Duration:N", "Days:Q"]
            ).properties(height=240)
            render_chart(chart)

        st.subheader("Investigation conclusion")
        st.write(result["observation"])
        if result["prediction_assessment"] in ["False Negative", "False Positive"]:
            st.warning(result["conclusion"])
        else:
            st.success(result["conclusion"])
        st.subheader("Recommended checks")
        for check in result["recommended_checks"]:
            st.write(f"• {check}")
        with st.expander("Investigation limitations"):
            for limitation in result["limitations"]:
                st.write(f"• {limitation}")
        with st.expander("Complete investigation evidence"):
            st.json(result)
        st.download_button(
            "Download investigation (JSON)",
            data=json.dumps(result, default=str, indent=2, ensure_ascii=False),
            file_name=f"investigation_{observed['order_item_id']}.json",
            mime="application/json"
        )


# ==================================================
# 6 — MODEL PERFORMANCE
# ==================================================
elif page == "Model Performance":
    page_header("Machine Learning Performance",
                "Compare validation models, held-out results, and the selected decision threshold.")
    try:
        performance = load_model_performance()
        test = performance["test_metrics"]
        st.success(f"Selected model: {performance['selected_model']}")
        st.caption(performance["evaluation_scope"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Test accuracy", f"{test['accuracy']:.2%}")
        c2.metric("Precision", f"{test['precision']:.2%}")
        c3.metric("Recall", f"{test['recall']:.2%}")
        c1, c2, c3 = st.columns(3)
        c1.metric("F1 score", f"{test['f1']:.4f}")
        c2.metric("ROC-AUC", f"{test['roc_auc']:.4f}")
        c3.metric("Balanced accuracy", f"{test['balanced_accuracy']:.2%}")
        st.caption(f"{format_number(test['test_records'])} independent test records · "
                   f"Saved classification threshold: {test['threshold']:.2f}")

        with st.container(border=True):
            st.subheader("Validation model comparison")
            validation = pd.DataFrame(performance["validation_metrics"])
            metrics = [m for m in ["accuracy", "precision", "recall", "f1", "roc_auc",
                                   "balanced_accuracy"] if m in validation.columns]
            selected = st.selectbox("Compare metric", metrics, format_func=lambda m: METRIC_LABELS[m])
            chart = alt.Chart(validation).mark_bar(cornerRadiusEnd=4, size=68).encode(
                x=alt.X("model:N", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y(f"{selected}:Q", title=METRIC_LABELS[selected],
                        scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format=".0%")),
                color=alt.Color("model:N", scale=alt.Scale(range=["#56CCF2", "#8B9CF8"]),
                                legend=None),
                tooltip=["model:N", alt.Tooltip(f"{selected}:Q", title=METRIC_LABELS[selected],
                                               format=".4f")]
            ).properties(height=260)
            render_chart(chart)
            st.dataframe(validation, hide_index=True, width="stretch")

        with st.container(border=True):
            st.subheader("Final test versus baseline")
            baseline = pd.DataFrame({
                "Model": ["Always-late baseline", performance["selected_model"]],
                "Accuracy": [performance["baseline_accuracy"], test["accuracy"]]
            })
            chart = alt.Chart(baseline).mark_bar(cornerRadiusEnd=4, size=68).encode(
                x=alt.X("Model:N", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Accuracy:Q", scale=alt.Scale(domain=[0, 1]),
                        axis=alt.Axis(format=".0%")),
                color=alt.Color("Model:N", scale=alt.Scale(range=["#637895", "#2DD4BF"]),
                                legend=None),
                tooltip=["Model:N", alt.Tooltip("Accuracy:Q", format=".2%")]
            ).properties(height=230)
            render_chart(chart)
            improvement = (test["accuracy"] - performance["baseline_accuracy"]) * 100
            st.metric("Improvement over baseline", f"{improvement:.2f} pp",
                      help="Percentage-point difference in test accuracy.")

        with st.container(border=True):
            st.subheader("Confusion matrix")
            matrix = performance["confusion_matrix"]
            confusion = pd.DataFrame(
                [[matrix["true_negative"], matrix["false_positive"]],
                 [matrix["false_negative"], matrix["true_positive"]]],
                index=["Actual non-late", "Actual late"],
                columns=["Predicted non-late", "Predicted late"]
            )
            data = pd.DataFrame({
                "Actual": ["Non-Late", "Non-Late", "Late", "Late"],
                "Predicted": ["Non-Late", "Late", "Non-Late", "Late"],
                "Records": [
                    matrix["true_negative"], matrix["false_positive"],
                    matrix["false_negative"], matrix["true_positive"]
                ]
            })
            data["Row Share"] = data["Records"] / data.groupby("Actual")["Records"].transform("sum")
            mode = st.radio("Display", ["Counts", "Row percentages"], horizontal=True,
                            key="confusion_mode")
            metric = "Records" if mode == "Counts" else "Row Share"
            fmt = ",.0f" if mode == "Counts" else ".1%"
            peak = float(data[metric].max())
            base = alt.Chart(data).encode(
                x=alt.X("Predicted:N", title="Predicted outcome", sort=["Non-Late", "Late"],
                        axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Actual:N", title="Actual outcome", sort=["Non-Late", "Late"])
            )
            heatmap = base.mark_rect(cornerRadius=6, stroke="#111D2E", strokeWidth=4).encode(
                color=alt.Color(f"{metric}:Q",
                                scale=alt.Scale(range=["#1E304B", "#56CCF2"]),
                                legend=alt.Legend(title=mode, format=fmt)),
                tooltip=["Actual:N", "Predicted:N",
                         alt.Tooltip("Records:Q", format=",.0f"),
                         alt.Tooltip("Row Share:Q", format=".1%")]
            )
            labels = base.mark_text(font=FONT, fontSize=22, fontWeight="bold").encode(
                text=alt.Text(f"{metric}:Q", format=fmt),
                color=alt.condition(alt.datum[metric] > peak * 0.6,
                                    alt.value("#081320"), alt.value("#EFF6FF"))
            )
            render_chart((heatmap + labels).properties(height=260))
            st.dataframe(confusion, width="stretch")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("True positive", format_number(matrix["true_positive"]))
            c2.metric("True negative", format_number(matrix["true_negative"]))
            c3.metric("False positive", format_number(matrix["false_positive"]))
            c4.metric("False negative", format_number(matrix["false_negative"]))

        with st.container(border=True):
            st.subheader("Threshold optimization")
            threshold_file = BASE_DIR / "reports" / "decision_tree_thresholds.csv"
            if threshold_file.exists():
                thresholds = pd.read_csv(threshold_file).sort_values("threshold")
                thresholds["threshold"] = thresholds["threshold"].round(4)
                threshold_metrics = [
                    m for m in ["accuracy", "balanced_accuracy", "precision", "recall", "f1"]
                    if m in thresholds.columns
                ]
                choices = sorted(float(n) for n in thresholds["threshold"].dropna().unique())
                if choices and threshold_metrics:
                    chosen = st.select_slider(
                        "Explore a validation threshold (does not change the saved model)",
                        options=choices,
                        value=min(choices, key=lambda n: abs(n - float(test["threshold"]))),
                        format_func=lambda n: f"{n:.2f}"
                    )
                    row = thresholds.loc[thresholds["threshold"] == chosen].iloc[0]
                    cards = st.columns(len(threshold_metrics))
                    for column, metric in zip(cards, threshold_metrics):
                        column.metric(METRIC_LABELS[metric], f"{row[metric]:.2%}")
                    selected_metrics = st.multiselect(
                        "Metrics on chart", threshold_metrics, default=threshold_metrics,
                        format_func=lambda m: METRIC_LABELS[m]
                    )
                    if selected_metrics:
                        trend = thresholds.melt(id_vars="threshold", value_vars=selected_metrics,
                                                var_name="Metric", value_name="Score")
                        trend["Metric"] = trend["Metric"].map(METRIC_LABELS)
                        lines = alt.Chart(trend).mark_line(point=True).encode(
                            x=alt.X("threshold:Q", title="Validation threshold"),
                            y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 1]),
                                    axis=alt.Axis(format=".0%")),
                            color=alt.Color("Metric:N", scale=alt.Scale(range=PALETTE)),
                            tooltip=[alt.Tooltip("threshold:Q", format=".2f"),
                                     "Metric:N", alt.Tooltip("Score:Q", format=".3f")]
                        )
                        rule = alt.Chart(pd.DataFrame({"Selected": [chosen]})).mark_rule(
                            color="#E7EDF6", strokeDash=[5, 4]
                        ).encode(x="Selected:Q")
                        render_chart((lines + rule).properties(height=300))
                    else:
                        st.info("Select at least one metric to plot.")
                    st.caption("These are saved validation results only. The production threshold "
                               "and held-out test metrics remain unchanged.")
                st.dataframe(thresholds, hide_index=True, width="stretch")
            else:
                st.info("Threshold comparison report unavailable.")

        st.warning("The model does not identify every late delivery. False positives and false "
                   "negatives must be considered in decision-making.")
    except Exception as error:
        show_error(error)


# ==================================================
# 7 — SYSTEM INFORMATION
# ==================================================
elif page == "System Information":
    page_header("System Information",
                "AI-Assisted Supply Chain Logistics Risk Monitoring and Incident Investigation System")
    with st.container(border=True):
        st.subheader("Project objective")
        st.write("Integrate heterogeneous historical logistics data and provide risk analysis, "
                 "machine learning predictions, and evidence-based incident investigation.")
        st.subheader("System architecture")
        st.markdown("""
1. Historical data sources
2. Inspection, validation, preparation and harmonization
3. SQLite database
4. Machine learning models
5. Controlled backend functions
6. Evidence-based incident investigation
7. Interactive dashboards
""")
    st.subheader("Technologies")
    technology = pd.DataFrame({
        "Technology": ["Python", "Pandas", "NumPy", "SQLite", "Scikit-learn", "Joblib",
                       "FastAPI", "React", "Streamlit", "Altair", "Git", "GitHub"],
        "Purpose": ["Core programming", "Data processing", "Numerical operations", "Database",
                    "Machine learning", "Saved model loading", "Backend API", "Original frontend",
                    "Cloud dashboard", "Interactive charts", "Version control", "Source repository"]
    })
    st.dataframe(technology, hide_index=True, width="stretch")
    with st.expander("Implemented features", expanded=True):
        st.markdown("""
- Five independent integrated data sources
- Data validation and chronological model splitting
- Historical risk and delivery analysis
- Logistic Regression and Decision Tree comparison
- Saved model and order-specific delay prediction
- Evidence-based investigations
- React and Streamlit dashboards
""")
    with st.expander("Future project development"):
        st.markdown("""
- Connected simulated logistics environment
- Linked shipments, vehicles, drivers and route visualization
- Simulated GPS, telemetry, cold-chain and fuel monitoring
- Weather and traffic integration
- LLM-powered investigation and evidence-supported incident cause analysis
- Operational alerts and incident management
""")
    st.warning("The current MVP uses independent historical datasets. It does not monitor live "
               "vehicles or prove exact incident causes. Connected simulation and LLM integration "
               "are planned for the extended project.")

st.divider()
st.caption("Logistics Risk Monitoring · Historical decision-support MVP")
