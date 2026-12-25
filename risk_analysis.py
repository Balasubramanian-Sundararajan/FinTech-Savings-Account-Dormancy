import streamlit as st
import pandas as pd
import plotly.express as px

from db import fetch_data


# ==========================================
# Risk Analysis Dashboard
# ==========================================

def show_risk_analysis():

    st.header("Customer Risk Analysis")

    st.caption(
        "Identify high-risk customers and analyze "
        "customer churn risk patterns."
    )

    risk_colors = {
        "High": "#DC3545",
        "Medium": "#FFC107",
        "Low": "#28A745"
    }

    risk_order = ["High", "Medium", "Low"]

    # ==========================================
    # Load Customer Risk Data from MySQL
    # ==========================================

    query = """
        SELECT
            c.customer_id,
            c.age,
            c.region,
            c.employment_type,
            c.annual_income_inr,
            c.account_tenure_months,
            c.app_plan,
            c.monthly_transactions,
            c.monthly_spend_inr,
            c.average_balance_inr,
            c.failed_payments_6m,
            c.support_tickets_6m,
            c.days_since_last_login,
            c.has_savings_goal,
            c.auto_save_enabled,
            c.churn_90d,
            r.churn_score,
            r.churn_score_percent,
            r.predicted_churn,
            r.predicted_risk_category,
            r.retention_priority,
            r.recommended_action_days,
            r.retention_recommendation

        FROM fintech_customers c

        INNER JOIN customer_risk_predictions r

            ON c.customer_id = r.customer_id
    """

    try:

        df = fetch_data(query)

        if df.empty:

            st.warning("No customer risk records found.")

            return

        st.success(
            f"Successfully loaded {len(df):,} "
            "customer risk records from MySQL."
        )

    except Exception as e:

        st.error(f"Database connection error: {e}")

        return

    df["churn_score_percent"] = pd.to_numeric(
        df["churn_score_percent"],
        errors="coerce"
    )

    # ==========================================
    # Interactive Filters
    # ==========================================

    st.subheader("Risk Analysis Filters")

    col1, col2, col3 = st.columns(3)

    with col1:

        selected_risks = st.multiselect(
            "Risk Category",
            options=risk_order,
            default=risk_order
        )

    with col2:

        regions = sorted(
            df["region"].dropna().unique().tolist()
        )

        selected_regions = st.multiselect(
            "Region",
            options=regions,
            default=[]
        )

    with col3:

        plans = sorted(
            df["app_plan"].dropna().unique().tolist()
        )

        selected_plans = st.multiselect(
            "App Plan",
            options=plans,
            default=[]
        )

    score_range = st.slider(
        "Churn Score Range (%)",
        min_value=0.0,
        max_value=100.0,
        value=(0.0, 100.0),
        step=0.1
    )

    filtered_df = df.copy()

    filtered_df = filtered_df[
        filtered_df["predicted_risk_category"]
        .isin(selected_risks)
    ]

    if selected_regions:

        filtered_df = filtered_df[
            filtered_df["region"]
            .isin(selected_regions)
        ]

    if selected_plans:

        filtered_df = filtered_df[
            filtered_df["app_plan"]
            .isin(selected_plans)
        ]

    filtered_df = filtered_df[
        filtered_df["churn_score_percent"]
        .between(score_range[0], score_range[1])
    ]

    if filtered_df.empty:

        st.warning(
            "No customers match the selected filters."
        )

        return

    st.divider()

    # ==========================================
    # Risk Summary KPIs
    # ==========================================

    st.subheader("Customer Risk Summary")

    total_customers = len(filtered_df)

    high_risk = int(
        (
            filtered_df["predicted_risk_category"]
            == "High"
        ).sum()
    )

    medium_risk = int(
        (
            filtered_df["predicted_risk_category"]
            == "Medium"
        ).sum()
    )

    low_risk = int(
        (
            filtered_df["predicted_risk_category"]
            == "Low"
        ).sum()
    )

    average_score = filtered_df[
        "churn_score_percent"
    ].mean()

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    c2.metric(
        "High Risk",
        f"{high_risk:,}"
    )

    c3.metric(
        "Medium Risk",
        f"{medium_risk:,}"
    )

    c4.metric(
        "Low Risk",
        f"{low_risk:,}"
    )

    c5.metric(
        "Average Churn Score",
        f"{average_score:.2f}%"
    )

    st.divider()

    # ==========================================
    # Risk Distribution Summary
    # ==========================================

    risk_summary = (
        filtered_df
        .groupby("predicted_risk_category")
        .agg(
            Total_Customers=("customer_id", "count"),
            Average_Churn_Score=(
                "churn_score_percent", "mean"
            ),
            Predicted_Churners=(
                "predicted_churn", "sum"
            )
        )
        .reindex(risk_order, fill_value=0)
        .reset_index()
    )

    risk_summary["Percentage"] = (
        risk_summary["Total_Customers"]
        / total_customers * 100
    ).round(2)

    risk_summary["Average_Churn_Score"] = (
        risk_summary["Average_Churn_Score"]
        .round(2)
    )

    col1, col2 = st.columns(2)

    # ==========================================
    # Chart 1 - Risk Distribution Pie Chart
    # ==========================================

    with col1:

        fig = px.pie(
            risk_summary,
            names="predicted_risk_category",
            values="Total_Customers",
            title="Customer Risk Distribution",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            hole=0.4
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ==========================================
    # Chart 2 - Risk Distribution Bar Chart
    # ==========================================

    with col2:

        fig = px.bar(
            risk_summary,
            x="predicted_risk_category",
            y="Total_Customers",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            category_orders={
                "predicted_risk_category": risk_order
            },
            text="Total_Customers",
            title="Customers by Risk Category"
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Risk Category",
            yaxis_title="Total Customers"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Risk Summary Table")

    st.dataframe(
        risk_summary,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ==========================================
    # Chart 3 - Region-wise Risk Analysis
    # ==========================================

    st.subheader("Region-wise Risk Analysis")

    region_risk = (
        filtered_df
        .assign(
            region=filtered_df["region"]
            .fillna("Unknown")
        )
        .groupby([
            "region",
            "predicted_risk_category"
        ])
        .size()
        .reset_index(name="Total_Customers")
    )

    fig = px.bar(
        region_risk,
        x="region",
        y="Total_Customers",
        color="predicted_risk_category",
        color_discrete_map=risk_colors,
        barmode="stack",
        title="Customer Risk Distribution by Region",
        category_orders={
            "predicted_risk_category": risk_order
        }
    )

    fig.update_layout(
        xaxis_title="Region",
        yaxis_title="Total Customers"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # Chart 4 - App Plan Risk Analysis
    # ==========================================

    st.subheader("App Plan-wise Risk Analysis")

    plan_risk = (
        filtered_df
        .assign(
            app_plan=filtered_df["app_plan"]
            .fillna("Unknown")
        )
        .groupby([
            "app_plan",
            "predicted_risk_category"
        ])
        .size()
        .reset_index(name="Total_Customers")
    )

    fig = px.bar(
        plan_risk,
        x="app_plan",
        y="Total_Customers",
        color="predicted_risk_category",
        color_discrete_map=risk_colors,
        barmode="group",
        title="Customer Risk by App Subscription Plan",
        category_orders={
            "predicted_risk_category": risk_order
        }
    )

    fig.update_layout(
        xaxis_title="App Plan",
        yaxis_title="Total Customers"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # Chart 5 - Churn Score Distribution
    # ==========================================

    st.subheader("Customer Churn Score Distribution")

    fig = px.histogram(
        filtered_df,
        x="churn_score_percent",
        color="predicted_risk_category",
        color_discrete_map=risk_colors,
        nbins=50,
        title="Distribution of Customer Churn Scores"
    )

    fig.update_layout(
        xaxis_title="Churn Score (%)",
        yaxis_title="Number of Customers"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # Risk Factors Analysis
    # ==========================================

    st.subheader("Customer Risk Factors")

    col1, col2 = st.columns(2)

    # Chart 6 - Failed Payments

    with col1:

        fig = px.box(
            filtered_df,
            x="predicted_risk_category",
            y="failed_payments_6m",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            category_orders={
                "predicted_risk_category": risk_order
            },
            title="Failed Payments by Risk Category"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Chart 7 - Support Tickets

    with col2:

        fig = px.box(
            filtered_df,
            x="predicted_risk_category",
            y="support_tickets_6m",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            category_orders={
                "predicted_risk_category": risk_order
            },
            title="Support Tickets by Risk Category"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    col1, col2 = st.columns(2)

    # Chart 8 - Account Tenure

    with col1:

        fig = px.box(
            filtered_df,
            x="predicted_risk_category",
            y="account_tenure_months",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            category_orders={
                "predicted_risk_category": risk_order
            },
            title="Account Tenure by Risk Category"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Chart 9 - Average Balance

    with col2:

        fig = px.box(
            filtered_df,
            x="predicted_risk_category",
            y="average_balance_inr",
            color="predicted_risk_category",
            color_discrete_map=risk_colors,
            category_orders={
                "predicted_risk_category": risk_order
            },
            title="Account Balance by Risk Category"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ==========================================
    # High Risk Customers
    # ==========================================

    st.subheader("High Risk Customer Identification")

    high_risk_df = filtered_df[
        filtered_df["predicted_risk_category"]
        == "High"
    ].sort_values(
        "churn_score",
        ascending=False
    )

    if not high_risk_df.empty:

        st.warning(
            f"{len(high_risk_df):,} customers "
            "are classified as High Risk."
        )

        display_count = st.selectbox(
            "Number of Customers to Display",
            [10, 50, 100, 500, 1000],
            index=2
        )

        display_columns = [
            "customer_id",
            "age",
            "region",
            "app_plan",
            "account_tenure_months",
            "average_balance_inr",
            "failed_payments_6m",
            "support_tickets_6m",
            "churn_score_percent",
            "predicted_risk_category",
            "retention_priority",
            "recommended_action_days",
            "retention_recommendation"
        ]

        st.dataframe(
            high_risk_df[display_columns]
            .head(display_count),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download High Risk Customers",
            data=high_risk_df[display_columns]
            .to_csv(index=False),
            file_name="high_risk_customers.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No high-risk customers in the "
            "selected filters."
        )

    st.divider()

    # ==========================================
    # Retention Recommendation Analysis
    # ==========================================

    st.subheader("Retention Recommendation Analysis")

    recommendation_summary = (
        filtered_df["retention_recommendation"]
        .fillna("Not Available")
        .value_counts()
        .reset_index()
    )

    recommendation_summary.columns = [
        "Recommendation",
        "Total_Customers"
    ]

    fig = px.bar(
        recommendation_summary,
        x="Total_Customers",
        y="Recommendation",
        orientation="h",
        text="Total_Customers",
        title="Recommended Customer Retention Actions"
    )

    fig.update_layout(
        yaxis={
            "categoryorder": "total ascending"
        },
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        recommendation_summary,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ==========================================
    # Download Risk Reports
    # ==========================================

    st.subheader("Download Risk Analysis Reports")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.download_button(
            label="Download Risk Summary",
            data=risk_summary.to_csv(index=False),
            file_name="risk_summary.csv",
            mime="text/csv"
        )

    with c2:

        st.download_button(
            label="Download Region Risk Report",
            data=region_risk.to_csv(index=False),
            file_name="region_risk_report.csv",
            mime="text/csv"
        )

    with c3:

        st.download_button(
            label="Download Plan Risk Report",
            data=plan_risk.to_csv(index=False),
            file_name="plan_risk_report.csv",
            mime="text/csv"
        )

    export_df = filtered_df.drop(
        columns=["churn_90d"],
        errors="ignore"
    )

    st.download_button(
        label="Download Complete Filtered Risk Report",
        data=export_df.to_csv(index=False),
        file_name="customer_risk_analysis.csv",
        mime="text/csv"
    )

    st.caption(
        "Risk categories represent model predictions, "
        "not confirmed customer churn. "
        "Full customer scoring includes training records "
        "and is not an independent model evaluation."
    )