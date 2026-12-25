import streamlit as st
import pandas as pd
import plotly.express as px

from db import fetch_data
from customer_analytics import show_customer_analytics
from model_performance import show_model_performance
from churn_prediction import show_churn_prediction
from risk_analysis import show_risk_analysis
from business_insights import show_business_insights
from retention_strategy import show_retention_strategy
from download_reports import show_download_reports


st.set_page_config(
    page_title="FinTech Churn Analytics",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 FinTech Savings Account Dormancy")
st.subheader("Customer Churn Prediction Using Machine Learning")

st.caption("HCL GUVI AI/ML Capstone Project")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Executive Overview",
        "Customer Analytics",
        "Model Performance",
        "Churn Prediction",
        "Risk Analysis",
        "Business Insights",
        "Retention Strategy",
        "Download Reports"
    ]
)

if page == "Executive Overview":

    st.header("Executive Overview")

    try:

        summary = fetch_data("""
            SELECT
                COUNT(*) AS total_customers,
                SUM(churn_90d = 1) AS churned_customers,
                SUM(churn_90d = 0) AS non_churned,
                AVG(churn_90d) * 100 AS churn_rate
            FROM fintech_customers
        """)

        risk = fetch_data("""
            SELECT *
            FROM vw_customer_risk_summary
        """)

        st.sidebar.success(
            "MySQL Connected Successfully"
        )

    except Exception as e:

        st.error("Unable to connect or query MySQL.")
        st.error(type(e).__name__)
        st.stop()

    row = summary.iloc[0]

    total = int(row["total_customers"])

    churned = int(row["churned_customers"])

    non_churned = int(row["non_churned"])

    churn_rate = float(row["churn_rate"])

    high_risk = int(
        risk.loc[
            risk["predicted_risk_category"] == "High",
            "total_customers"
        ].sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        f"{total:,}"
    )

    col2.metric(
        "Churned Customers",
        f"{churned:,}"
    )

    col3.metric(
        "Actual Churn Rate",
        f"{churn_rate:.2f}%"
    )

    col4.metric(
        "High Risk Customers",
        f"{high_risk:,}"
    )

    st.divider()

    churn_df = pd.DataFrame({
        "Status": [
            "Non-Churned",
            "Churned"
        ],
        "Customers": [
            non_churned,
            churned
        ]
    })

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            churn_df,
            names="Status",
            values="Customers",
            hole=0.5,
            title="Actual Churn Distribution",
            color="Status",
            color_discrete_map={
                "Non-Churned": "seagreen",
                "Churned": "tomato"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.bar(
            risk,
            x="predicted_risk_category",
            y="total_customers",
            color="predicted_risk_category",
            title="Customer Risk Distribution",
            text_auto=True,
            category_orders={
                "predicted_risk_category": [
                    "Low",
                    "Medium",
                    "High"
                ]
            },
            color_discrete_map={
                "High": "tomato",
                "Medium": "orange",
                "Low": "seagreen"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Customer Risk Summary")

    st.dataframe(
        risk,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Machine Learning Model")

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Model", "Extra Trees")
    m2.metric("ROC-AUC", "0.7336")
    m3.metric("Recall", "35.70%")
    m4.metric("Threshold", "0.065")

    st.caption(
        "Model metrics from the Phase 8 held-out test dataset."
    )

elif page == "Customer Analytics":
    show_customer_analytics()

elif page == "Model Performance":
    show_model_performance()

elif page == "Churn Prediction":
    show_churn_prediction()

elif page == "Risk Analysis":
    show_risk_analysis()

elif page == "Business Insights":
    show_business_insights()

elif page == "Retention Strategy":
    show_retention_strategy()

elif page == "Download Reports":
    show_download_reports()

else:
    st.warning("Invalid dashboard page.")

    st.info(
        "This module will be implemented "
        "in the next step."
    )
st.divider()

st.caption(
    "FinTech Customer Churn Analytics | "
    "HCL GUVI AI/ML Project"
)