import streamlit as st
import pandas as pd
import plotly.express as px

from db import fetch_data


def show_customer_analytics():

    st.header("Customer Analytics")

    st.caption(
        "Explore customer demographics, "
        "financial behaviour and churn patterns."
    )

    try:

        df = fetch_data("""
            SELECT *
            FROM fintech_customers
        """)

    except Exception as e:

        st.error("Unable to load customer data.")
        st.error(type(e).__name__)
        return

    # Customer Filters

    st.subheader("Customer Filters")

    col1, col2, col3 = st.columns(3)

    with col1:

        regions = st.multiselect(
            "Select Region",
            sorted(
                df["region"].dropna().unique()
            )
        )

    with col2:

        employment = st.multiselect(
            "Employment Type",
            sorted(
                df["employment_type"]
                .dropna().unique()
            )
        )

    with col3:

        plans = st.multiselect(
            "App Plan",
            sorted(
                df["app_plan"].dropna().unique()
            )
        )

    filtered_df = df.copy()

    if regions:

        filtered_df = filtered_df[
            filtered_df["region"].isin(regions)
        ]

    if employment:

        filtered_df = filtered_df[
            filtered_df["employment_type"]
            .isin(employment)
        ]

    if plans:

        filtered_df = filtered_df[
            filtered_df["app_plan"].isin(plans)
        ]

    if filtered_df.empty:

        st.warning("No matching customers found.")
        return

    # KPI Metrics

    total = len(filtered_df)

    churned = int(
        filtered_df["churn_90d"].sum()
    )

    churn_rate = churned / total * 100

    avg_balance = (
        filtered_df["average_balance_inr"].mean()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Customers",
        f"{total:,}"
    )

    c2.metric(
        "Churned Customers",
        f"{churned:,}"
    )

    c3.metric(
        "Churn Rate",
        f"{churn_rate:.2f}%"
    )

    c4.metric(
        "Average Balance",
        f"₹{avg_balance:,.2f}"
    )

    st.divider()

    # Churn Status

    filtered_df["Churn Status"] = (
        filtered_df["churn_90d"].map({
            0: "Non-Churned",
            1: "Churned"
        })
    )

    # Customer Age Distribution

    left, right = st.columns(2)

    with left:

        fig = px.histogram(
            filtered_df,
            x="age",
            nbins=20,
            title="Customer Age Distribution",
            color_discrete_sequence=["steelblue"]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Region Wise Churn

    with right:

        region_df = (
            filtered_df.groupby("region")
            ["churn_90d"]
            .mean()
            .mul(100)
            .reset_index(name="Churn Rate")
        )

        fig = px.bar(
            region_df,
            x="region",
            y="Churn Rate",
            color="region",
            title="Region-Wise Churn Rate (%)",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Employment and App Plan Analysis

    left, right = st.columns(2)

    with left:

        employment_df = (
            filtered_df.groupby("employment_type")
            ["churn_90d"]
            .mean()
            .mul(100)
            .reset_index(name="Churn Rate")
        )

        fig = px.bar(
            employment_df,
            x="employment_type",
            y="Churn Rate",
            color="employment_type",
            title="Employment-Wise Churn Rate (%)",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        plan_df = (
            filtered_df.groupby("app_plan")
            ["churn_90d"]
            .mean()
            .mul(100)
            .reset_index(name="Churn Rate")
        )

        fig = px.bar(
            plan_df,
            x="app_plan",
            y="Churn Rate",
            color="app_plan",
            title="App Plan-Wise Churn Rate (%)",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Financial Behaviour Analysis

    st.subheader("Customer Financial Behaviour")

    left, right = st.columns(2)

    with left:

        fig = px.box(
            filtered_df,
            x="Churn Status",
            y="monthly_transactions",
            color="Churn Status",
            title="Monthly Transactions vs Churn"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.box(
            filtered_df,
            x="Churn Status",
            y="average_balance_inr",
            color="Churn Status",
            title="Account Balance vs Churn"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Customer Engagement

    st.subheader("Customer Engagement Analysis")

    left, right = st.columns(2)

    with left:

        fig = px.histogram(
            filtered_df,
            x="days_since_last_login",
            color="Churn Status",
            title="Customer Login Inactivity",
            barmode="overlay"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.box(
            filtered_df,
            x="Churn Status",
            y="failed_payments_6m",
            color="Churn Status",
            title="Failed Payments vs Churn"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Customer Data Table

    st.subheader("Customer Data")

    st.write(
        f"Matching Customers: {total:,}"
    )

    display_rows = st.selectbox(
        "Number of rows to display",
        [100, 500, 1000, 5000]
    )

    st.dataframe(
        filtered_df.head(display_rows),
        use_container_width=True,
        hide_index=True
    )

    # Download Filtered Data

    st.download_button(
        label="Download Filtered Customer Data",
        data=filtered_df.to_csv(index=False),
        file_name="filtered_customers.csv",
        mime="text/csv"
    )