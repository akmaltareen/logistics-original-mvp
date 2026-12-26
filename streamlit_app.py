
import streamlit as st
import pandas as pd
import altair as alt


from pathlib import Path
from fastapi import HTTPException
from cloud_bootstrap import prepare_cloud_files

prepare_cloud_files()
from backend.main import (
    get_summary,
    get_dataco_records,
    get_source_records,
    investigate_dataco,
    get_model_performance
)


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Logistics Risk Monitoring System",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

SOURCE_NAMES = {
    "primary_logistics": "Dynamic Supply Chain",
    "dataco_order_items": "DataCo Supply Chain",
    "truck_mobility": "DT-CARGO",
    "cold_chain_readings": "Cold Chain",
    "dpf_observations": "DPF Operational Data"
}


# ==================================================
# BACKEND DATA LOADING
# ==================================================

@st.cache_data(ttl=60)
def load_summary():
    return get_summary()


@st.cache_data(ttl=60)
def load_model_performance():
    return get_model_performance()


try:
    summary = load_summary()

except HTTPException as error:
    st.error(str(error.detail))
    st.stop()

except Exception as error:
    st.error(f"Unable to connect to backend data: {error}")
    st.stop()


source_data = pd.DataFrame([
    {
        "Dataset": SOURCE_NAMES.get(source, source),
        "Records": count
    }
    for source, count in summary["source_counts"].items()
])

risk_data = pd.DataFrame(
    summary["risk_distribution"]
)

delivery_data = pd.DataFrame(
    summary["delivery_distribution"]
)

delivery_data["Delivery Status"] = (
    delivery_data["late_delivery_risk"]
    .map({
        0: "Non-Late",
        1: "Late"
    })
)

high_risk = int(
    risk_data.loc[
        risk_data["risk_classification"] == "High Risk",
        "records"
    ].sum()
)

late_records = int(
    delivery_data.loc[
        delivery_data["late_delivery_risk"] == 1,
        "records"
    ].sum()
)

eligible_records = int(
    delivery_data["records"].sum()
)

primary_total = summary["source_counts"][
    "primary_logistics"
]

total_dataco = summary["source_counts"][
    "dataco_order_items"
]

total_tracks = summary["source_counts"][
    "truck_mobility"
]

valid_tracks = summary["valid_truck_tracks"]


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def format_number(value):
    return f"{value:,}"


def percentage(value, total):
    if total == 0:
        return 0.0
    return value / total


# ==================================================
# REUSABLE CHARTS
# ==================================================

def render_risk_charts():

    left, right = st.columns(2)

    with left:

        st.subheader("Logistics Risk Distribution")

        risk_chart = (
            alt.Chart(risk_data)
            .mark_arc(innerRadius=75)
            .encode(
                theta=alt.Theta("records:Q"),
                color=alt.Color(
                    "risk_classification:N",
                    scale=alt.Scale(
                        domain=[
                            "High Risk",
                            "Moderate Risk",
                            "Low Risk"
                        ],
                        range=[
                            "#dc2626",
                            "#d97706",
                            "#16a34a"
                        ]
                    ),
                    legend=alt.Legend(
                        title="Risk Level"
                    )
                ),
                tooltip=[
                    alt.Tooltip(
                        "risk_classification:N",
                        title="Risk Level"
                    ),
                    alt.Tooltip(
                        "records:Q",
                        title="Records",
                        format=","
                    )
                ]
            )
            .properties(height=320)
        )

        st.altair_chart(risk_chart)

        st.caption(
            "Recorded risk classifications in the "
            "Dynamic Supply Chain dataset."
        )

    with right:

        st.subheader("Delivery Delay Distribution")

        delivery_chart = (
            alt.Chart(delivery_data)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                x=alt.X(
                    "Delivery Status:N",
                    title="Delivery Status"
                ),
                y=alt.Y(
                    "records:Q",
                    title="Order Items"
                ),
                color=alt.Color(
                    "Delivery Status:N",
                    scale=alt.Scale(
                        domain=["Late", "Non-Late"],
                        range=["#dc2626", "#16a34a"]
                    ),
                    legend=None
                ),
                tooltip=[
                    "Delivery Status",
                    alt.Tooltip(
                        "records:Q",
                        format=","
                    )
                ]
            )
            .properties(height=320)
        )

        st.altair_chart(delivery_chart)

        st.caption(
            "Historical DataCo delivery outcomes."
        )


def render_source_chart():

    chart = (
        alt.Chart(source_data)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X(
                "Records:Q",
                title="Number of Records"
            ),
            y=alt.Y(
                "Dataset:N",
                sort="-x",
                title=None
            ),
            color=alt.Color(
                "Dataset:N",
                legend=None
            ),
            tooltip=[
                "Dataset",
                alt.Tooltip(
                    "Records:Q",
                    format=","
                )
            ]
        )
        .properties(height=280)
    )

    st.altair_chart(chart)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🚚 Logistics Risk")

st.sidebar.caption(
    "Monitoring and Incident Investigation System"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Risk Analytics",
        "Data Explorer",
        "Data Quality",
        "Incident Investigation",
        "Model Performance",
        "System Information"
    ]
)

st.sidebar.divider()

st.sidebar.success("Database Connected")

st.sidebar.metric(
    "Integrated Sources",
    summary["total_sources"]
)

st.sidebar.caption(
    "Historical Decision Support"
)


# ==================================================
# PAGE 1 — OVERVIEW
# ==================================================

if page == "Overview":

    st.title("Logistics Risk Monitoring Dashboard")

    st.caption(
        "AI-Assisted Supply Chain Logistics Risk "
        "Monitoring and Incident Investigation System"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Observations",
        format_number(summary["total_records"])
    )

    c2.metric(
        "Data Sources",
        summary["total_sources"]
    )

    c3.metric(
        "Historical High Risk",
        format_number(high_risk)
    )

    c4.metric(
        "Late Delivery Records",
        format_number(late_records)
    )

    st.divider()

    # Risk and delivery charts
    render_risk_charts()

    st.divider()

    # Additional operational statistics
    st.subheader("Operational Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Eligible Delivery Records",
        format_number(eligible_records)
    )

    c2.metric(
        "Valid Truck Tracks",
        format_number(valid_tracks)
    )

    c3.metric(
        "Cold Chain Readings",
        format_number(
            summary["source_counts"][
                "cold_chain_readings"
            ]
        )
    )

    st.divider()

    st.subheader("Integrated Data Sources")

    left, right = st.columns(2)

    with left:

        st.dataframe(
            source_data,
            hide_index=True
        )

    with right:

        render_source_chart()

    st.info(
        "The system integrates five independent historical "
        "datasets into one database. Cross-source vehicle "
        "and shipment identities are not assumed."
    )


# ==================================================
# PAGE 2 — RISK ANALYTICS
# ==================================================

elif page == "Risk Analytics":

    st.title("Risk Analytics")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "High Risk Rate",
        f"{percentage(high_risk, primary_total):.2%}"
    )

    c2.metric(
        "Historical Late Delivery Rate",
        f"{percentage(late_records, eligible_records):.2%}"
    )

    c3.metric(
        "Non-Late Delivery Rate",
        f"{percentage(eligible_records - late_records, eligible_records):.2%}"
    )

    st.divider()

    render_risk_charts()

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Risk Distribution Details")

        risk_table = risk_data.copy()

        risk_table["Percentage"] = (
            risk_table["records"] /
            primary_total * 100
        ).round(2)

        st.dataframe(
            risk_table,
            hide_index=True
        )

    with right:

        st.subheader("Delivery Distribution Details")

        delivery_table = delivery_data[
            [
                "Delivery Status",
                "records"
            ]
        ].copy()

        delivery_table["Percentage"] = (
            delivery_table["records"] /
            eligible_records * 100
        ).round(2)

        st.dataframe(
            delivery_table,
            hide_index=True
        )

    st.subheader("Dataset Contribution")

    render_source_chart()


# ==================================================
# PAGE 3 — DATA EXPLORER
# ==================================================

elif page == "Data Explorer":

    st.title("Dataset Explorer")

    st.caption(
        "Retrieve and inspect historical records "
        "from all five data sources."
    )

    sources = {
        "Dynamic Supply Chain": "primary",
        "DataCo Supply Chain": "dataco",
        "DT-CARGO": "truck",
        "Cold Chain": "cold-chain",
        "DPF Operational Data": "dpf"
    }

    source_descriptions = {
        "primary": (
            "Historical logistics conditions, "
            "risk classifications and operational indicators."
        ),
        "dataco": (
            "Historical order items, shipping information "
            "and delivery outcomes."
        ),
        "truck": (
            "Research truck movement, speed, "
            "distance and vehicle information."
        ),
        "cold-chain": (
            "Temperature and humidity readings "
            "from research refrigerators."
        ),
        "dpf": (
            "Operational fuel and efficiency-related "
            "research measurements."
        )
    }

    selected_source = st.selectbox(
        "Select Dataset",
        list(sources.keys())
    )

    source = sources[selected_source]

    st.info(source_descriptions[source])

    totals = {
        "primary": primary_total,
        "dataco": eligible_records,
        "truck": total_tracks,
        "cold-chain": summary["source_counts"][
            "cold_chain_readings"
        ],
        "dpf": summary["source_counts"][
            "dpf_observations"
        ]
    }

    total_records = totals[source]

    c1, c2 = st.columns(2)

    with c1:

        limit = st.selectbox(
            "Records per page",
            [10, 25, 50, 100]
        )

    total_pages = max(
        1,
        (total_records + limit - 1) // limit
    )

    with c2:

        page_number = st.number_input(
            "Page Number",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key=f"page_{source}_{limit}"
        )

    offset = (int(page_number) - 1) * limit

    try:

        if source == "dataco":

            result = get_dataco_records(
                limit=limit,
                offset=offset
            )

        else:

            result = get_source_records(
                source=source,
                limit=limit,
                offset=offset
            )

        records = pd.DataFrame(
            result["records"]
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Available Records",
            format_number(total_records)
        )

        c2.metric(
            "Returned Records",
            len(records)
        )

        c3.metric(
            "Returned Columns",
            len(records.columns)
        )

        st.caption(
            f"Page {page_number:,} of {total_pages:,}"
        )

        if source == "dataco":

            st.caption(
                "Showing eligible, non-canceled "
                "delivery records."
            )

        st.dataframe(
            records,
            hide_index=True
        )

        st.download_button(
            label="Download Current Page as CSV",
            data=records.to_csv(index=False),
            file_name=f"{source}_page_{page_number}.csv",
            mime="text/csv"
        )

    except HTTPException as error:

        st.error(str(error.detail))


# ==================================================
# PAGE 4 — DATA QUALITY
# ==================================================

elif page == "Data Quality":

    st.title("Data Quality and Validation")

    st.caption(
        "Monitoring the suitability of data for analysis."
    )

    excluded_deliveries = (
        total_dataco - eligible_records
    )

    excluded_tracks = (
        total_tracks - valid_tracks
    )

    left, right = st.columns(2)

    with left:

        st.subheader("DataCo Delivery Validation")

        st.metric(
            "Total Order Items",
            format_number(total_dataco)
        )

        st.metric(
            "Eligible Order Items",
            format_number(eligible_records)
        )

        st.metric(
            "Excluded from Delay Analysis",
            format_number(excluded_deliveries)
        )

        delivery_valid_rate = percentage(
            eligible_records,
            total_dataco
        )

        st.progress(
            delivery_valid_rate
        )

        st.write(
            f"Eligible records: {delivery_valid_rate:.2%}"
        )

        st.caption(
            "Canceled delivery records were excluded "
            "from delay analysis."
        )

    with right:

        st.subheader("Truck Mobility Validation")

        st.metric(
            "Total Truck Tracks",
            format_number(total_tracks)
        )

        st.metric(
            "Valid Speed Analysis Tracks",
            format_number(valid_tracks)
        )

        st.metric(
            "Excluded from Speed Analysis",
            format_number(excluded_tracks)
        )

        truck_valid_rate = percentage(
            valid_tracks,
            total_tracks
        )

        st.progress(
            truck_valid_rate
        )

        st.write(
            f"Valid speed-analysis records: "
            f"{truck_valid_rate:.2%}"
        )

        st.caption(
            "Records with invalid speed measurements "
            "or other relevant measurement issues "
            "were excluded from speed analysis."
        )

    st.divider()

    st.subheader("Data Quality Comparison")

    quality_data = pd.DataFrame({
        "Dataset": [
            "DataCo",
            "DT-CARGO"
        ],
        "Eligible Records": [
            eligible_records,
            valid_tracks
        ],
        "Excluded Records": [
            excluded_deliveries,
            excluded_tracks
        ]
    })

    st.bar_chart(
        quality_data.set_index("Dataset"),
        stack=True
    )

    st.dataframe(
        quality_data,
        hide_index=True
    )

    st.info(
        "Excluded records have not been automatically "
        "deleted. They remain stored for traceability."
    )

    st.subheader("Data Validation Approach")

    st.write(
        """
        - Missing-value inspection
        - Duplicate-record inspection
        - Timestamp validation
        - GPS coordinate validation
        - Delivery label validation
        - Vehicle identifier validation
        - Speed consistency validation
        - Target leakage prevention
        - Chronological train-validation-test splitting
        """
    )


# ==================================================
# PAGE 5 — INCIDENT INVESTIGATION
# ==================================================

elif page == "Incident Investigation":

    st.title("Incident Investigation")

    st.caption(
        "Retrieve historical evidence and compare "
        "observed delivery outcomes with ML predictions."
    )

    with st.form("investigation_form"):

        item_id = st.number_input(
            "Order Item ID",
            min_value=1,
            value=167580,
            step=1
        )

        submitted = st.form_submit_button(
            "Investigate Order",
            type="primary"
        )

    if submitted:

        try:

            with st.spinner("Investigating order..."):

                result = investigate_dataco(
                    int(item_id)
                )

            observed = result["observed_record"]

            prediction = result["model_prediction"]

            probability = float(
                prediction[
                    "predicted_delay_probability"
                ]
            )

            # Main investigation statistics
            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Scheduled Shipping",
                f"{observed['days_for_shipment_scheduled']} days"
            )

            c2.metric(
                "Actual Shipping",
                f"{observed['days_for_shipping_real']} days"
            )

            c3.metric(
                "Shipping Deviation",
                f"{result['shipping_deviation_days']} days"
            )

            c4.metric(
                "Estimated Delay Probability",
                f"{probability:.1%}"
            )

            st.divider()

            left, right = st.columns(2)

            with left:

                st.subheader("Observed Evidence")

                evidence = {
                    "Source": result["source"],
                    "Order ID": observed["order_id"],
                    "Order Item ID": observed["order_item_id"],
                    "Order Date": observed["order_datetime"],
                    "Country": observed["order_country"],
                    "Shipping Mode": observed["shipping_mode"],
                    "Scheduled Shipping": (
                        f"{observed['days_for_shipment_scheduled']} days"
                    ),
                    "Actual Shipping": (
                        f"{observed['days_for_shipping_real']} days"
                    ),
                    "Actual Delivery Status": (
                        observed["delivery_status"]
                    )
                }

                for field, value in evidence.items():

                    st.write(f"**{field}:** {value}")

            with right:

                st.subheader("Machine Learning Assessment")

                st.write(
                    f"**Model:** {prediction['model']}"
                )

                st.metric(
                    "Delay Probability",
                    f"{probability:.1%}"
                )

                st.progress(probability)

                st.write(
                    "**Classification Threshold:**",
                    prediction["threshold"]
                )

                if prediction["predicted_late_delivery"] == 1:

                    st.error(
                        "Predicted Late Delivery"
                    )

                else:

                    st.success(
                        "Predicted Non-Late Delivery"
                    )

                st.write(
                    "**Actual Status:**",
                    observed["delivery_status"]
                )

                st.write(
                    "**Assessment:**",
                    result["prediction_assessment"]
                )

                held_out = (
                    "Yes"
                    if prediction["held_out_test_record"]
                    else "No"
                )

                st.write(
                    "**Independent Test Record:**",
                    held_out
                )

                st.caption(
                    "Model probability is an estimate, "
                    "not a guaranteed delivery outcome."
                )

            st.divider()

            # Scheduled versus actual chart
            st.subheader("Shipping Duration Comparison")

            duration_data = pd.DataFrame({
                "Shipping Duration": [
                    "Scheduled",
                    "Actual"
                ],
                "Days": [
                    observed["days_for_shipment_scheduled"],
                    observed["days_for_shipping_real"]
                ]
            })

            duration_chart = (
                alt.Chart(duration_data)
                .mark_bar(cornerRadiusEnd=4)
                .encode(
                    x=alt.X(
                        "Shipping Duration:N",
                        title=None
                    ),
                    y=alt.Y(
                        "Days:Q",
                        title="Shipping Days"
                    ),
                    color=alt.Color(
                        "Shipping Duration:N",
                        scale=alt.Scale(
                            domain=[
                                "Scheduled",
                                "Actual"
                            ],
                            range=[
                                "#2563eb",
                                "#d97706"
                            ]
                        ),
                        legend=None
                    ),
                    tooltip=[
                        "Shipping Duration",
                        "Days"
                    ]
                )
                .properties(height=260)
            )

            st.altair_chart(duration_chart)

            # Investigation conclusion
            st.subheader("Investigation Conclusion")

            st.write(
                result["observation"]
            )

            if result["prediction_assessment"] in [
                "False Negative",
                "False Positive"
            ]:

                st.warning(
                    result["conclusion"]
                )

            else:

                st.success(
                    result["conclusion"]
                )

            st.subheader("Recommended Checks")

            for check in result["recommended_checks"]:

                st.write(f"• {check}")

            with st.expander("Investigation Limitations"):

                for limitation in result["limitations"]:

                    st.write(f"• {limitation}")

            with st.expander("Complete Investigation Evidence"):

                st.json(result)

        except HTTPException as error:

            st.error(str(error.detail))

    else:

        st.info(
            "Enter a valid order item ID "
            "and click Investigate Order."
        )

        st.write("**Example Order Item IDs:**")

        st.code(
            "5\n167580\n167587\n167589",
            language=None
        )


# ==================================================
# PAGE 6 — MODEL PERFORMANCE
# ==================================================

elif page == "Model Performance":

    st.title("Machine Learning Performance")

    try:

        performance = load_model_performance()

        test = performance["test_metrics"]

        st.success(
            f"Selected Model: "
            f"{performance['selected_model']}"
        )

        st.caption(
            performance["evaluation_scope"]
        )

        # Main performance metrics
        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Test Accuracy",
            f"{test['accuracy']:.2%}"
        )

        c2.metric(
            "Precision",
            f"{test['precision']:.2%}"
        )

        c3.metric(
            "Recall",
            f"{test['recall']:.2%}"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "F1 Score",
            f"{test['f1']:.4f}"
        )

        c2.metric(
            "ROC-AUC",
            f"{test['roc_auc']:.4f}"
        )

        c3.metric(
            "Balanced Accuracy",
            f"{test['balanced_accuracy']:.2%}"
        )

        st.write(
            "**Independent Test Records:**",
            format_number(
                int(test["test_records"])
            )
        )

        st.write(
            "**Classification Threshold:**",
            test["threshold"]
        )

        st.divider()

        # Model comparison
        st.subheader("Validation Model Comparison")

        validation = pd.DataFrame(
            performance["validation_metrics"]
        )

        st.dataframe(
            validation,
            hide_index=True
        )

        st.bar_chart(
            validation.set_index("model")[
                [
                    "accuracy",
                    "precision",
                    "recall",
                    "f1",
                    "roc_auc"
                ]
            ]
        )

        st.divider()

        # Baseline comparison
        st.subheader("Final Model vs Baseline")

        baseline = pd.DataFrame({
            "Model": [
                "Always-Late Baseline",
                "Decision Tree"
            ],
            "Accuracy (%)": [
                performance["baseline_accuracy"] * 100,
                test["accuracy"] * 100
            ]
        })

        baseline_chart = (
            alt.Chart(baseline)
            .mark_bar(cornerRadiusEnd=4)
            .encode(
                x=alt.X(
                    "Model:N",
                    title=None
                ),
                y=alt.Y(
                    "Accuracy (%):Q",
                    scale=alt.Scale(domain=[0, 100])
                ),
                color=alt.Color(
                    "Model:N",
                    legend=None
                ),
                tooltip=[
                    "Model",
                    alt.Tooltip(
                        "Accuracy (%):Q",
                        format=".2f"
                    )
                ]
            )
            .properties(height=300)
        )

        st.altair_chart(baseline_chart)

        improvement = (
            test["accuracy"] -
            performance["baseline_accuracy"]
        ) * 100

        st.metric(
            "Accuracy Improvement Over Baseline",
            f"{improvement:.2f} percentage points"
        )

        st.divider()

        # Confusion matrix
        st.subheader("Confusion Matrix")

        matrix = performance["confusion_matrix"]

        confusion = pd.DataFrame(
            [
                [
                    matrix["true_negative"],
                    matrix["false_positive"]
                ],
                [
                    matrix["false_negative"],
                    matrix["true_positive"]
                ]
            ],
            index=[
                "Actual Non-Late",
                "Actual Late"
            ],
            columns=[
                "Predicted Non-Late",
                "Predicted Late"
            ]
        )

        st.dataframe(confusion)

        matrix_data = pd.DataFrame({
            "Actual": [
                "Non-Late",
                "Non-Late",
                "Late",
                "Late"
            ],
            "Predicted": [
                "Non-Late",
                "Late",
                "Non-Late",
                "Late"
            ],
            "Records": [
                matrix["true_negative"],
                matrix["false_positive"],
                matrix["false_negative"],
                matrix["true_positive"]
            ]
        })

        heatmap = (
            alt.Chart(matrix_data)
            .mark_rect()
            .encode(
                x=alt.X(
                    "Predicted:N",
                    title="Predicted Outcome"
                ),
                y=alt.Y(
                    "Actual:N",
                    title="Actual Outcome"
                ),
                color=alt.Color(
                    "Records:Q",
                    scale=alt.Scale(
                        scheme="blues"
                    )
                ),
                tooltip=[
                    "Actual",
                    "Predicted",
                    "Records"
                ]
            )
        )

        labels = (
            alt.Chart(matrix_data)
            .mark_text(
                size=22,
                fontWeight="bold"
            )
            .encode(
                x="Predicted:N",
                y="Actual:N",
                text=alt.Text(
                    "Records:Q",
                    format=","
                ),
                color=alt.condition(
                    alt.datum.Records > 3000,
                    alt.value("white"),
                    alt.value("#172033")
                )
            )
        )

        st.altair_chart(
            (heatmap + labels).properties(
                height=300
            )
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "True Positive",
            format_number(
                matrix["true_positive"]
            )
        )

        c2.metric(
            "True Negative",
            format_number(
                matrix["true_negative"]
            )
        )

        c3.metric(
            "False Positive",
            format_number(
                matrix["false_positive"]
            )
        )

        c4.metric(
            "False Negative",
            format_number(
                matrix["false_negative"]
            )
        )

        st.divider()

        # Threshold comparison
        st.subheader("Threshold Optimization")

        threshold_file = (
            BASE_DIR /
            "reports" /
            "decision_tree_thresholds.csv"
        )

        if threshold_file.exists():

            thresholds = pd.read_csv(
                threshold_file
            )

            st.line_chart(
                thresholds.set_index("threshold")[
                    [
                        "accuracy",
                        "balanced_accuracy",
                        "precision",
                        "recall",
                        "f1"
                    ]
                ]
            )

            st.dataframe(
                thresholds,
                hide_index=True
            )

        else:

            st.info(
                "Threshold comparison report unavailable."
            )

        st.warning(
            "The model does not identify every late delivery "
            "correctly. False negatives and false positives "
            "must be considered during decision-making."
        )

    except HTTPException as error:

        st.error(str(error.detail))


# ==================================================
# PAGE 7 — SYSTEM INFORMATION
# ==================================================

elif page == "System Information":

    st.title("System Information")

    st.subheader("Project Title")

    st.write(
        "AI-Assisted Supply Chain Logistics Risk "
        "Monitoring and Incident Investigation System"
    )

    st.subheader("Project Objective")

    st.write(
        "To integrate heterogeneous logistics datasets "
        "and provide historical risk analysis, machine "
        "learning predictions and evidence-based "
        "incident investigations."
    )

    st.divider()

    st.subheader("System Architecture")

    st.markdown(
        """
        1. Historical data sources
        2. Data inspection and validation
        3. Data preparation and harmonization
        4. SQLite database
        5. Machine learning models
        6. Controlled backend functions
        7. Incident investigation
        8. Interactive dashboards
        """
    )

    st.subheader("Technologies Used")

    technologies = pd.DataFrame({
        "Technology": [
            "Python",
            "Pandas",
            "NumPy",
            "SQLite",
            "Scikit-learn",
            "Joblib",
            "FastAPI",
            "React",
            "Streamlit",
            "Altair",
            "Git",
            "GitHub"
        ],
        "Purpose": [
            "Programming language",
            "Data processing",
            "Numerical processing",
            "Database storage",
            "Machine learning",
            "Model serialization",
            "Backend API",
            "Original frontend",
            "Alternative dashboard",
            "Interactive charts",
            "Version control",
            "Source code repository"
        ]
    })

    st.dataframe(
        technologies,
        hide_index=True
    )

    st.divider()

    st.subheader("Implemented Features")

    features = [
        "Five independent integrated data sources",
        "Historical logistics risk analysis",
        "Data quality validation",
        "SQLite database integration",
        "Chronological data splitting",
        "Target leakage prevention measures",
        "Logistic Regression and Decision Tree comparison",
        "Saved machine learning model",
        "Delivery delay prediction",
        "Evidence-based historical investigation",
        "React dashboard",
        "Streamlit dashboard"
    ]

    for feature in features:

        st.write(f"✅ {feature}")

    st.subheader("Future Project Development")

    future_features = [
        "Connected simulated logistics environment",
        "Linked shipments, vehicles and drivers",
        "Simulated GPS and vehicle telemetry",
        "Route and map visualization",
        "Connected cold-chain monitoring",
        "Fuel and vehicle efficiency monitoring",
        "Weather and traffic integration",
        "LLM-powered investigation assistant",
        "Evidence-supported incident cause analysis",
        "Operational alerts and incident management"
    ]

    for feature in future_features:

        st.write(f"⬜ {feature}")

    st.subheader("Current Limitations")

    st.warning(
        """
        - Current datasets represent historical observations.
        - Independent data sources are not assumed to
          represent the same shipments or vehicles.
        - Machine learning predictions are not guarantees.
        - Exact incident causes require supporting evidence.
        - Live vehicle monitoring is not yet implemented.
        - Connected operational simulation is planned
          for the extended project.
        """
    )


# ==================================================
# APPLICATION FOOTER
# ==================================================

st.divider()

st.caption(
    "Logistics Risk Monitoring and Incident Investigation "
    "| Historical Decision-Support MVP"
)
