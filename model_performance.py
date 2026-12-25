import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json

from pathlib import Path


ARTIFACT_DIR = (
    Path(__file__).resolve().parent
    / "fintech_threshold_artifacts"
)


@st.cache_data
def load_report(filename):

    return pd.read_csv(
        ARTIFACT_DIR / filename
    )


def show_model_performance():

    st.header("Model Performance")

    st.caption(
        "Machine learning evaluation, "
        "threshold optimization and "
        "business performance."
    )

    try:

        with open(
            ARTIFACT_DIR / "threshold_config.json",
            "r",
            encoding="utf-8"
        ) as file:

            config = json.load(file)

        test_results = load_report(
            "final_test_results.csv"
        )

        classification = load_report(
            "final_classification_report.csv"
        )

        threshold_comparison = load_report(
            "threshold_comparison.csv"
        )

        threshold_analysis = load_report(
            "threshold_analysis.csv"
        )

        business_cost = load_report(
            "business_cost_analysis.csv"
        )

        confusion_report = load_report(
            "final_confusion_matrix.csv"
        )

    except Exception as e:

        st.error(
            f"Unable to load model reports: {e}"
        )

        return

    # Model Information

       # Model Information

    st.subheader("Final Model Information")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Selected Model",
        "Extra Trees"
    )

    c2.metric(
        "Optimized Threshold",
        f'{config["optimal_threshold"]:.3f}'
    )

    c3.metric(
        "Test Customers",
        "20,000"
    )

    st.divider()

    # Phase 8 Verified Test Metrics

    st.subheader("Final Test Performance")

    tn = 17262
    fp = 1738
    fn = 643
    tp = 357

    accuracy = (tp + tn) / (tp + tn + fp + fn)

    precision = tp / (tp + fp)

    recall = tp / (tp + fn)

    f1 = (
        2 * precision * recall
        / (precision + recall)
    )

    roc_auc = 0.733586

    average_precision = 0.182023

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Accuracy",
        f"{accuracy:.2%}"
    )

    c2.metric(
        "Precision",
        f"{precision:.2%}"
    )

    c3.metric(
        "Recall",
        f"{recall:.2%}"
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "F1 Score",
        f"{f1:.4f}"
    )

    c5.metric(
        "ROC-AUC",
        f"{roc_auc:.4f}"
    )

    c6.metric(
        "Average Precision",
        f"{average_precision:.4f}"
    )

    st.caption(
        "Metrics from the fixed Phase 8 "
        "held-out test dataset."
    )

    # Performance Metrics Chart

    metrics_df = pd.DataFrame({

        "Metric": [
            "Accuracy",
            "Precision",
            "Recall",
            "F1 Score",
            "ROC-AUC",
            "Average Precision"
        ],

        "Score": [
            accuracy,
            precision,
            recall,
            f1,
            roc_auc,
            average_precision
        ]
    })

    left, right = st.columns(2)

    with left:

        fig = px.bar(

            metrics_df,

            x="Metric",

            y="Score",

            color="Metric",

            text_auto=".3f",

            title="Model Performance Metrics",

            range_y=[0, 1]
        )

        fig.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Confusion Matrix

    with right:

        fig = go.Figure(

            data=go.Heatmap(

                z=[
                    [tn, fp],
                    [fn, tp]
                ],

                x=[
                    "Predicted Non-Churn",
                    "Predicted Churn"
                ],

                y=[
                    "Actual Non-Churn",
                    "Actual Churn"
                ],

                text=[
                    [tn, fp],
                    [fn, tp]
                ],

                texttemplate="%{text}",

                colorscale="Blues"
            )
        )

        fig.update_layout(
            title="Confusion Matrix",
            xaxis_title="Predicted Class",
            yaxis_title="Actual Class"
        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Confusion Matrix Explanation

    st.subheader(
        "Confusion Matrix Interpretation"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "True Negatives",
        f"{tn:,}"
    )

    c2.metric(
        "False Positives",
        f"{fp:,}"
    )

    c3.metric(
        "False Negatives",
        f"{fn:,}"
    )

    c4.metric(
        "True Positives",
        f"{tp:,}"
    )

    st.info(
        "The model identifies 357 out of "
        "1,000 actual churners in the test "
        "dataset at the optimized threshold."
    )

    # Classification Report

    st.subheader("Classification Report")

    st.dataframe(
        classification,
        use_container_width=True,
        hide_index=True
    )

    # Threshold Optimization

    st.subheader("Threshold Optimization")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Default Threshold",
        "0.500"
    )

    c2.metric(
        "F1-Based Threshold",
        "0.067"
    )

    c3.metric(
        "Business Threshold",
        f'{config["optimal_threshold"]:.3f}'
    )

    st.dataframe(
        threshold_comparison,
        use_container_width=True,
        hide_index=True
    )

    with st.expander(
        "View Complete Threshold Analysis"
    ):

        st.dataframe(
            threshold_analysis,
            use_container_width=True,
            hide_index=True
        )

    # Business Cost Analysis

    st.subheader("Business Cost Analysis")

    baseline_cost = 1000000

    optimized_cost = 852500

    estimated_savings = (
        baseline_cost - optimized_cost
    )

    savings_percent = (
        estimated_savings
        / baseline_cost * 100
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Baseline Cost",
        f"₹{baseline_cost:,}"
    )

    c2.metric(
        "Optimized Cost",
        f"₹{optimized_cost:,}"
    )

    c3.metric(
        "Potential Savings",
        f"₹{estimated_savings:,}",
        f"{savings_percent:.2f}% reduction"
    )

    cost_df = pd.DataFrame({

        "Strategy": [
            "Without Intervention",
            "ML-Based Targeting"
        ],

        "Cost": [
            baseline_cost,
            optimized_cost
        ]
    })

    fig = px.bar(

        cost_df,

        x="Strategy",

        y="Cost",

        color="Strategy",

        text_auto=True,

        title="Estimated Business Cost Comparison"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Illustrative costs assume ₹100 per "
        "contact, ₹1,000 per missed churner "
        "and 100% retention effectiveness."
    )

    st.dataframe(
        business_cost,
        use_container_width=True,
        hide_index=True
    )

    # Download Reports

    st.subheader("Download Model Reports")

    reports = {

        "Final Test Results":
            test_results,

        "Classification Report":
            classification,

        "Confusion Matrix":
            confusion_report,

        "Threshold Comparison":
            threshold_comparison,

        "Business Cost Analysis":
            business_cost
    }

    for name, report in reports.items():

        st.download_button(

            label=f"Download {name}",

            data=report.to_csv(index=False),

            file_name=(
                name.lower()
                .replace(" ", "_")
                + ".csv"
            ),

            mime="text/csv",

            key=f"download_{name}"
        )