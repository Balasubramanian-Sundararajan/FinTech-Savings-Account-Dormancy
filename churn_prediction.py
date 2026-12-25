import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import plotly.graph_objects as go

from pathlib import Path
from db import fetch_data


ARTIFACT_DIR = (
    Path(__file__).resolve().parent
    / "fintech_threshold_artifacts"
)


# ==========================================
# Load Machine Learning Model
# ==========================================

@st.cache_resource
def load_prediction_model():

    model = joblib.load(
        ARTIFACT_DIR / "final_model.pkl"
    )

    with open(
        ARTIFACT_DIR / "threshold_config.json",
        "r",
        encoding="utf-8"
    ) as file:

        config = json.load(file)

    return model, config


# ==========================================
# Risk Classification
# ==========================================

def classify_risk(score, high_threshold,
                  medium_threshold):

    if score >= high_threshold:
        return "High"

    elif score >= medium_threshold:
        return "Medium"

    return "Low"


# ==========================================
# Retention Recommendation
# ==========================================

def get_recommendation(row, risk):

    if risk == "Low":
        return "Continue regular customer engagement."

    if row["failed_payments_6m"] >= 2:
        return "Resolve repeated payment failures."

    if row["support_tickets_6m"] >= 2:
        return "Provide priority customer support."

    if row["days_since_last_login"] > 30:
        return "Send personalized re-engagement notifications."

    if row["account_tenure_months"] <= 6:
        return "Improve customer onboarding."

    if row["auto_save_enabled"] == 0:
        return "Encourage auto-save adoption."

    if row["has_savings_goal"] == 0:
        return "Encourage personalized savings goals."

    return "Provide personalized retention support."


# ==========================================
# Main Prediction Dashboard
# ==========================================

def show_churn_prediction():

    st.header("Customer Churn Prediction")

    st.caption(
        "Predict customer churn risk using "
        "the trained Extra Trees model."
    )

    # Load Model

    try:

        model, config = load_prediction_model()

        input_features = config["input_features"]

        high_threshold = float(
            config["optimal_threshold"]
        )

        medium_threshold = float(
            config["recall_based_threshold"]
        )

        if not (
            0 <= medium_threshold
            <= high_threshold <= 1
        ):
            raise ValueError("Invalid risk thresholds.")

        positive_index = list(model.classes_).index(1)

    except Exception as e:

        st.error(f"Unable to load model: {e}")

        return

    st.success("Machine Learning Model Loaded Successfully")

    # Model Information

    c1, c2, c3 = st.columns(3)

    c1.metric("Model", "Extra Trees")

    c2.metric(
        "High Risk Threshold",
        f"{high_threshold:.3f}"
    )

    c3.metric(
        "Medium Risk Threshold",
        f"{medium_threshold:.3f}"
    )

    individual_tab, batch_tab = st.tabs([
        "Individual Prediction",
        "Batch CSV Prediction"
    ])

    # ==========================================
    # Individual Customer Prediction
    # ==========================================

    with individual_tab:

        st.subheader("Enter Customer Details")

        try:

            options_df = fetch_data("""
                SELECT DISTINCT
                    region,
                    employment_type,
                    app_plan
                FROM fintech_customers
            """)

            regions = sorted(
                options_df["region"]
                .dropna().unique()
            )

            employment_types = sorted(
                options_df["employment_type"]
                .dropna().unique()
            )

            plans = sorted(
                options_df["app_plan"]
                .dropna().unique()
            )

        except Exception as e:

            st.error(f"Unable to load categories: {e}")

            return

        with st.form("customer_prediction_form"):

            # Customer Demographics

            st.subheader("Customer Demographics")

            col1, col2, col3 = st.columns(3)

            with col1:

                age = st.number_input(
                    "Customer Age",
                    min_value=18,
                    max_value=100,
                    value=35
                )

            with col2:

                region = st.selectbox(
                    "Region",
                    regions
                )

            with col3:

                employment_type = st.selectbox(
                    "Employment Type",
                    employment_types
                )

            # Account Information

            st.subheader("Account Information")

            col1, col2, col3 = st.columns(3)

            with col1:

                annual_income_inr = st.number_input(
                    "Annual Income (INR)",
                    min_value=0.0,
                    value=600000.0,
                    step=10000.0
                )

            with col2:

                account_tenure_months = st.number_input(
                    "Account Tenure (Months)",
                    min_value=0,
                    value=24
                )

            with col3:

                app_plan = st.selectbox(
                    "App Subscription Plan",
                    plans
                )

            # Financial Behaviour

            st.subheader("Financial Behaviour")

            col1, col2, col3 = st.columns(3)

            with col1:

                monthly_transactions = st.number_input(
                    "Monthly Transactions",
                    min_value=0,
                    value=15
                )

            with col2:

                monthly_spend_inr = st.number_input(
                    "Monthly Spend (INR)",
                    min_value=0.0,
                    value=5000.0,
                    step=500.0
                )

            with col3:

                average_balance_inr = st.number_input(
                    "Average Balance (INR)",
                    min_value=0.0,
                    value=10000.0,
                    step=1000.0
                )

            # Customer Engagement

            st.subheader("Customer Engagement")

            col1, col2, col3 = st.columns(3)

            with col1:

                failed_payments_6m = st.number_input(
                    "Failed Payments (6 Months)",
                    min_value=0,
                    value=0
                )

            with col2:

                support_tickets_6m = st.number_input(
                    "Support Tickets (6 Months)",
                    min_value=0,
                    value=0
                )

            with col3:

                days_since_last_login = st.number_input(
                    "Days Since Last Login",
                    min_value=0,
                    value=5
                )

            col1, col2 = st.columns(2)

            with col1:

                has_savings_goal = st.selectbox(
                    "Has Savings Goal",
                    [0, 1],
                    index=1,
                    format_func=lambda x:
                        "Yes" if x == 1 else "No"
                )

            with col2:

                auto_save_enabled = st.selectbox(
                    "Auto-Save Enabled",
                    [0, 1],
                    index=1,
                    format_func=lambda x:
                        "Yes" if x == 1 else "No"
                )

            submitted = st.form_submit_button(
                "Predict Customer Churn",
                type="primary"
            )

        # Prepare Input Data

        if submitted:

            st.session_state.pop(
                "individual_prediction", None
            )

            customer = {

                "age": age,

                "region": region,

                "employment_type": employment_type,

                "annual_income_inr": annual_income_inr,

                "account_tenure_months":
                    account_tenure_months,

                "app_plan": app_plan,

                "monthly_transactions":
                    monthly_transactions,

                "monthly_spend_inr":
                    monthly_spend_inr,

                "average_balance_inr":
                    average_balance_inr,

                "failed_payments_6m":
                    failed_payments_6m,

                "support_tickets_6m":
                    support_tickets_6m,

                "days_since_last_login":
                    days_since_last_login,

                "has_savings_goal":
                    has_savings_goal,

                "auto_save_enabled":
                    auto_save_enabled
            }

            input_df = pd.DataFrame([customer])

            try:

                X = input_df[input_features]

                score = float(
                    model.predict_proba(X)[0][positive_index]
                )

                predicted_churn = int(
                    score >= high_threshold
                )

                risk = classify_risk(
                    score,
                    high_threshold,
                    medium_threshold
                )

                recommendation = get_recommendation(
                    customer,
                    risk
                )

                result_df = input_df.copy()

                result_df["churn_score"] = score

                result_df["churn_score_percent"] = round(
                    score * 100, 2
                )

                result_df["predicted_churn"] = (
                    predicted_churn
                )

                result_df["predicted_risk_category"] = risk

                result_df["retention_recommendation"] = (
                    recommendation
                )

                st.session_state["individual_prediction"] = (
                    result_df
                )

            except Exception as e:

                st.error(f"Prediction failed: {e}")

        # Display Prediction Results

        if "individual_prediction" in st.session_state:

            result_df = st.session_state[
                "individual_prediction"
            ]

            result = result_df.iloc[0]

            score = float(result["churn_score"])

            risk = result["predicted_risk_category"]

            predicted_churn = int(
                result["predicted_churn"]
            )

            st.divider()

            st.subheader("Customer Prediction Results")

            st.caption(
                "Results for the last submitted customer."
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Churn Score",
                f"{score:.2%}"
            )

            c2.metric(
                "Predicted Class",
                "Churn" if predicted_churn
                else "Non-Churn"
            )

            c3.metric(
                "Risk Category",
                risk
            )

            # Churn Score Gauge

            fig = go.Figure(

                go.Indicator(

                    mode="gauge+number",

                    value=score * 100,

                    number={
                        "suffix": "%",
                        "valueformat": ".2f"
                    },

                    title={
                        "text": "Customer Churn Score"
                    },

                    gauge={

                        "axis": {
                            "range": [0, 100]
                        },

                        "bar": {
                            "color": "steelblue"
                        },

                        "steps": [

                            {
                                "range": [
                                    0,
                                    medium_threshold * 100
                                ],
                                "color": "lightgreen"
                            },

                            {
                                "range": [
                                    medium_threshold * 100,
                                    high_threshold * 100
                                ],
                                "color": "orange"
                            },

                            {
                                "range": [
                                    high_threshold * 100,
                                    100
                                ],
                                "color": "lightcoral"
                            }
                        ],

                        "threshold": {

                            "line": {
                                "color": "red",
                                "width": 4
                            },

                            "value": high_threshold * 100
                        }
                    }
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Risk Alert

            if risk == "High":

                st.error(
                    "High Risk Customer - "
                    "Immediate retention action required."
                )

            elif risk == "Medium":

                st.warning(
                    "Medium Risk Customer - "
                    "Preventive engagement required."
                )

            else:

                st.success(
                    "Low Risk Customer - "
                    "Continue regular engagement."
                )

            st.subheader("Retention Recommendation")

            st.info(
                result["retention_recommendation"]
            )

            st.download_button(

                label="Download Customer Prediction",

                data=result_df.to_csv(index=False),

                file_name="customer_prediction.csv",

                mime="text/csv"
            )

    # ==========================================
    # Batch CSV Prediction
    # ==========================================

    with batch_tab:

        st.subheader("Batch Customer Prediction")

        st.write(
            "Upload a CSV file containing "
            "customer information."
        )

        template_df = pd.DataFrame(
            columns=input_features
        )

        st.download_button(

            label="Download CSV Template",

            data=template_df.to_csv(index=False),

            file_name="prediction_template.csv",

            mime="text/csv"
        )

        with st.expander("Required Input Features"):

            st.write(input_features)

        uploaded_file = st.file_uploader(

            "Upload Customer CSV",

            type=["csv"],

            on_change=lambda: st.session_state.pop(
                "batch_prediction", None
            )
        )

        if uploaded_file is not None:

            try:

                batch_df = pd.read_csv(uploaded_file)

                if batch_df.empty:

                    st.warning("Uploaded CSV is empty.")

                    return

                missing_columns = [

                    column

                    for column in input_features

                    if column not in batch_df.columns
                ]

                if missing_columns:

                    st.error(
                        "Missing columns: "
                        + ", ".join(missing_columns)
                    )

                    return

                st.write(
                    f"Uploaded Records: {len(batch_df):,}"
                )

                st.dataframe(
                    batch_df.head(10),
                    use_container_width=True
                )

                if st.button(
                    "Run Batch Prediction",
                    type="primary"
                ):

                    st.session_state.pop(
                        "batch_prediction", None
                    )

                    batch_df = batch_df.copy()

                    categorical_columns = [
                        "region",
                        "employment_type",
                        "app_plan"
                    ]

                    numeric_columns = [
                        col for col in input_features
                        if col not in categorical_columns
                    ]

                    for col in numeric_columns:

                        batch_df[col] = pd.to_numeric(
                            batch_df[col],
                            errors="coerce"
                        )

                    # Validate Age

                    batch_df.loc[
                        ~batch_df["age"].between(18, 100),
                        "age"
                    ] = np.nan

                    X_batch = batch_df[input_features]

                    scores = model.predict_proba(
                        X_batch
                    )[:, positive_index]

                    batch_df["churn_score"] = scores

                    batch_df["churn_score_percent"] = (
                        scores * 100
                    ).round(2)

                    batch_df["predicted_churn"] = (
                        scores >= high_threshold
                    ).astype(int)

                    batch_df[
                        "predicted_risk_category"
                    ] = [

                        classify_risk(
                            score,
                            high_threshold,
                            medium_threshold
                        )

                        for score in scores
                    ]

                    batch_df[
                        "retention_recommendation"
                    ] = batch_df.apply(

                        lambda row: get_recommendation(
                            row,
                            row["predicted_risk_category"]
                        ),

                        axis=1
                    )

                    st.session_state["batch_prediction"] = (
                        batch_df
                    )

            except Exception as e:

                st.error(f"Batch prediction failed: {e}")

            # Display Batch Results

            if "batch_prediction" in st.session_state:

                batch_df = st.session_state[
                    "batch_prediction"
                ]

                st.success(
                    "Batch Prediction Completed Successfully"
                )

                risk_counts = batch_df[
                    "predicted_risk_category"
                ].value_counts()

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Total Customers",
                    f"{len(batch_df):,}"
                )

                c2.metric(
                    "High Risk",
                    int(risk_counts.get("High", 0))
                )

                c3.metric(
                    "Medium Risk",
                    int(risk_counts.get("Medium", 0))
                )

                c4.metric(
                    "Low Risk",
                    int(risk_counts.get("Low", 0))
                )

                st.dataframe(

                    batch_df.head(1000),

                    use_container_width=True,

                    hide_index=True
                )

                st.download_button(

                    label="Download Batch Predictions",

                    data=batch_df.to_csv(index=False),

                    file_name="batch_predictions.csv",

                    mime="text/csv"
                )

    st.divider()

    st.caption(
        "Risk categories are based on trained model "
        "scores and business-optimized thresholds. "
        "Scores are not guaranteed churn probabilities."
    )