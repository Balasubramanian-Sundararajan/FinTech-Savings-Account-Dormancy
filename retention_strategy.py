import streamlit as st
import pandas as pd
import plotly.express as px

from db import fetch_data


# ==========================================
# Retention Strategy Dashboard
# ==========================================

def show_retention_strategy():

    st.header("Customer Retention Strategy")

    st.caption(
        "Customer prioritization, retention campaigns, "
        "budget planning and actionable recommendations."
    )

    risk_order = ["High", "Medium", "Low"]

    risk_colors = {
        "High": "#DC3545",
        "Medium": "#FFC107",
        "Low": "#28A745"
    }

    # ==========================================
    # Load Customer Data from MySQL
    # ==========================================

    query = """
        SELECT
            c.customer_id,
            c.age,
            c.region,
            c.employment_type,
            c.app_plan,
            c.account_tenure_months,
            c.monthly_transactions,
            c.average_balance_inr,
            c.failed_payments_6m,
            c.support_tickets_6m,
            c.days_since_last_login,
            c.has_savings_goal,
            c.auto_save_enabled,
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

            st.warning("No customer records found.")

            return

        st.success(
            f"Successfully loaded {len(df):,} "
            "customer retention records from MySQL."
        )

    except Exception as e:

        st.error(f"Database connection error: {e}")

        return

    # Convert Numeric Columns

    numeric_columns = [

        "age",
        "account_tenure_months",
        "monthly_transactions",
        "average_balance_inr",
        "failed_payments_6m",
        "support_tickets_6m",
        "days_since_last_login",
        "has_savings_goal",
        "auto_save_enabled",
        "churn_score",
        "churn_score_percent",
        "recommended_action_days"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # ==========================================
    # Customer Retention KPIs
    # ==========================================

    st.subheader("Customer Retention Overview")

    total_customers = len(df)

    high_risk = int(
        (
            df["predicted_risk_category"]
            == "High"
        ).sum()
    )

    medium_risk = int(
        (
            df["predicted_risk_category"]
            == "Medium"
        ).sum()
    )

    low_risk = int(
        (
            df["predicted_risk_category"]
            == "Low"
        ).sum()
    )

    priority_customers = high_risk + medium_risk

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
        "Priority Customers",
        f"{priority_customers:,}"
    )

    st.divider()

    # ==========================================
    # Retention Strategy Tabs
    # ==========================================

    tab1, tab2, tab3, tab4, tab5 = st.tabs([

        "Retention Overview",

        "Customer Action List",

        "Campaign Planner",

        "Budget Planning",

        "Download Reports"

    ])

    # ==========================================
    # Prepare Retention Summary
    # ==========================================

    retention_summary = (

        df.groupby("predicted_risk_category")

        .agg(

            Total_Customers=(
                "customer_id", "count"
            ),

            Average_Churn_Score=(
                "churn_score_percent", "mean"
            ),

            Average_Balance=(
                "average_balance_inr", "mean"
            )

        )

        .reindex(risk_order, fill_value=0)

        .reset_index()
    )

    retention_summary["Percentage"] = (

        retention_summary["Total_Customers"]

        / total_customers * 100

    ).round(2)

    retention_summary["Average_Churn_Score"] = (

        retention_summary["Average_Churn_Score"]

        .round(2)
    )

    retention_summary["Average_Balance"] = (

        retention_summary["Average_Balance"]

        .round(2)
    )

    # ==========================================
    # Prepare Recommendation Summary
    # ==========================================

    recommendation_summary = (

        df.assign(

            retention_recommendation=

            df["retention_recommendation"]

            .fillna("Not Available")

        )

        .groupby([

            "predicted_risk_category",

            "retention_recommendation"

        ])

        .size()

        .reset_index(name="Total_Customers")
    )

    # ==========================================
    # TAB 1 - Retention Overview
    # ==========================================

    with tab1:

        st.subheader("Customer Retention Segmentation")

        col1, col2 = st.columns(2)

        with col1:

            fig = px.pie(

                retention_summary,

                names="predicted_risk_category",

                values="Total_Customers",

                color="predicted_risk_category",

                color_discrete_map=risk_colors,

                hole=0.45,

                title="Retention Customer Segments"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            fig = px.bar(

                retention_summary,

                x="predicted_risk_category",

                y="Total_Customers",

                color="predicted_risk_category",

                color_discrete_map=risk_colors,

                text="Total_Customers",

                category_orders={

                    "predicted_risk_category":
                        risk_order

                },

                title="Customer Retention Priorities"
            )

            fig.update_layout(
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.subheader("Retention Summary")

        st.dataframe(

            retention_summary,

            use_container_width=True,

            hide_index=True
        )

        # Retention Action Timeline

        st.subheader("Recommended Action Timeline")

        timeline_df = pd.DataFrame({

            "Risk Category": [
                "High",
                "Medium",
                "Low"
            ],

            "Priority": [
                "Priority 1",
                "Priority 2",
                "Priority 3"
            ],

            "Action Within Days": [
                1,
                7,
                30
            ],

            "Customers": [
                high_risk,
                medium_risk,
                low_risk
            ],

            "Strategy": [

                "Immediate retention review",

                "Preventive customer engagement",

                "Regular customer engagement"

            ]
        })

        st.dataframe(

            timeline_df,

            use_container_width=True,

            hide_index=True
        )

        fig = px.bar(

            timeline_df,

            x="Risk Category",

            y="Action Within Days",

            color="Risk Category",

            color_discrete_map=risk_colors,

            text="Action Within Days",

            title="Recommended Retention Action Days"
        )

        fig.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.error(
            "Priority 1: High-risk customers - "
            "Review within 24 hours."
        )

        st.warning(
            "Priority 2: Medium-risk customers - "
            "Engage within 7 days."
        )

        st.success(
            "Priority 3: Low-risk customers - "
            "Regular engagement within 30 days."
        )

        # Retention Recommendations

        st.subheader("Retention Recommendation Distribution")

        fig = px.bar(

            recommendation_summary,

            x="Total_Customers",

            y="retention_recommendation",

            color="predicted_risk_category",

            color_discrete_map=risk_colors,

            orientation="h",

            barmode="stack",

            title="Customer Retention Recommendations"
        )

        fig.update_layout(

            height=500,

            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ==========================================
    # TAB 2 - Customer Action List
    # ==========================================

    with tab2:

        st.subheader("Customer Retention Action List")

        col1, col2, col3 = st.columns(3)

        with col1:

            selected_risks = st.multiselect(

                "Select Risk Category",

                options=risk_order,

                default=["High"],

                key="retention_risk_filter"
            )

        with col2:

            selected_regions = st.multiselect(

                "Select Region",

                options=sorted(

                    df["region"]

                    .dropna()

                    .unique()

                    .tolist()
                ),

                default=[],

                key="retention_region_filter"
            )

        with col3:

            selected_plans = st.multiselect(

                "Select App Plan",

                options=sorted(

                    df["app_plan"]

                    .dropna()

                    .unique()

                    .tolist()
                ),

                default=[],

                key="retention_plan_filter"
            )

        customer_search = st.text_input(

            "Search Customer ID",

            placeholder="Enter customer ID"
        )

        action_df = df[

            df["predicted_risk_category"]

            .isin(selected_risks)

        ].copy()

        if selected_regions:

            action_df = action_df[

                action_df["region"]

                .isin(selected_regions)
            ]

        if selected_plans:

            action_df = action_df[

                action_df["app_plan"]

                .isin(selected_plans)
            ]

        if customer_search.strip():

            action_df = action_df[

                action_df["customer_id"]

                .astype(str)

                .str.contains(

                    customer_search.strip(),

                    case=False,

                    regex=False,

                    na=False
                )
            ]

        # Prioritize Customers by Risk Score

        action_df = action_df.sort_values(

            "churn_score",

            ascending=False
        )

        st.metric(

            "Matching Customers",

            f"{len(action_df):,}"
        )

        display_count = st.selectbox(

            "Number of Customers to Display",

            [10, 50, 100, 500, 1000],

            index=2
        )

        action_columns = [

            "customer_id",

            "region",

            "app_plan",

            "account_tenure_months",

            "average_balance_inr",

            "failed_payments_6m",

            "support_tickets_6m",

            "days_since_last_login",

            "churn_score_percent",

            "predicted_risk_category",

            "retention_priority",

            "recommended_action_days",

            "retention_recommendation"
        ]

        st.dataframe(

            action_df[action_columns]

            .head(display_count),

            use_container_width=True,

            hide_index=True
        )

        st.download_button(

            label="Download Customer Action List",

            data=action_df[action_columns]

            .to_csv(index=False),

            file_name="customer_retention_action_list.csv",

            mime="text/csv",

            disabled=action_df.empty
        )

    # ==========================================
    # TAB 3 - Campaign Planner
    # ==========================================

    with tab3:

        st.subheader("Retention Campaign Planner")

        campaign_strategies = pd.DataFrame({

            "Campaign": [

                "Payment Recovery",

                "Priority Customer Support",

                "New Customer Onboarding",

                "Customer Re-Engagement",

                "Auto-Save Promotion",

                "Savings Goal Promotion",

                "Personalized Retention"
            ],

            "Target Customers": [

                "Repeated payment failures",

                "Repeated support tickets",

                "Short account tenure",

                "Inactive customers",

                "Auto-save disabled",

                "No savings goal",

                "Other priority customers"
            ],

            "Channel": [

                "Support Call",

                "Support Call",

                "Email / App",

                "Push Notification",

                "In-App Notification",

                "Email / App",

                "Personalized Outreach"
            ],

            "Responsible Team": [

                "Payment Operations",

                "Customer Support",

                "Customer Success",

                "Marketing",

                "Product Team",

                "Product Team",

                "Retention Team"
            ]
        })

        st.dataframe(

            campaign_strategies,

            use_container_width=True,

            hide_index=True
        )

        st.divider()

        st.subheader("Create Retention Campaign")

        campaign_name = st.text_input(

            "Campaign Name",

            value="High Risk Customer Retention"
        )

        campaign_risks = st.multiselect(

            "Target Risk Categories",

            risk_order,

            default=["High"],

            key="campaign_risk_selection"
        )

        campaign_channel = st.selectbox(

            "Communication Channel",

            [

                "Support Call",

                "Email",

                "SMS",

                "Push Notification",

                "In-App Notification",

                "Personalized Outreach"
            ]
        )

        campaign_pool = df[

            df["predicted_risk_category"]

            .isin(campaign_risks)

        ].copy()

        recommendation_options = sorted(

            campaign_pool["retention_recommendation"]

            .dropna()

            .unique()

            .tolist()
        )

        selected_recommendations = st.multiselect(

            "Target Retention Recommendations",

            options=recommendation_options,

            default=[]
        )

        if selected_recommendations:

            campaign_pool = campaign_pool[

                campaign_pool["retention_recommendation"]

                .isin(selected_recommendations)
            ]

        campaign_pool = campaign_pool.sort_values(

            "churn_score",

            ascending=False
        )

        available_customers = len(campaign_pool)

        st.metric(

            "Eligible Campaign Customers",

            f"{available_customers:,}"
        )

        if available_customers > 0:

            campaign_size = st.number_input(

                "Number of Customers to Target",

                min_value=1,

                max_value=available_customers,

                value=min(1000, available_customers),

                step=1
            )

            campaign_df = campaign_pool.head(

                int(campaign_size)

            ).copy()

        else:

            campaign_df = campaign_pool.copy()

            st.warning(
                "No eligible customers selected."
            )

        campaign_df["campaign_name"] = campaign_name

        campaign_df["communication_channel"] = (

            campaign_channel
        )

        campaign_df["campaign_status"] = "Planned"

        campaign_df["campaign_rank"] = range(

            1,

            len(campaign_df) + 1
        )

        st.subheader("Campaign Preview")

        st.dataframe(

            campaign_df[[

                "campaign_rank",

                "customer_id",

                "churn_score_percent",

                "predicted_risk_category",

                "retention_recommendation",

                "communication_channel",

                "campaign_status"

            ]].head(100),

            use_container_width=True,

            hide_index=True
        )

        st.download_button(

            label="Download Campaign Customer List",

            data=campaign_df.to_csv(index=False),

            file_name="retention_campaign_customers.csv",

            mime="text/csv",

            disabled=campaign_df.empty
        )

        st.caption(
            "This planner creates a proposed campaign "
            "list only. It does not send messages or "
            "contact customers."
        )

    # ==========================================
    # TAB 4 - Budget Planning
    # ==========================================

    with tab4:

        st.subheader("Retention Campaign Budget Planning")

        col1, col2 = st.columns(2)

        with col1:

            campaign_budget = st.number_input(

                "Available Campaign Budget (INR)",

                min_value=0.0,

                value=500000.0,

                step=10000.0
            )

        with col2:

            cost_per_customer = st.number_input(

                "Contact Cost per Customer (INR)",

                min_value=1.0,

                value=100.0,

                step=10.0
            )

        budget_risks = st.multiselect(

            "Budget Target Risk Categories",

            risk_order,

            default=["High", "Medium"],

            key="budget_risk_selection"
        )

        budget_pool = df[

            df["predicted_risk_category"]

            .isin(budget_risks)

        ].sort_values(

            "churn_score",

            ascending=False
        )

        eligible_customers = len(budget_pool)

        affordable_customers = int(

            campaign_budget // cost_per_customer
        )

        targeted_customers = min(

            affordable_customers,

            eligible_customers
        )

        estimated_campaign_cost = (

            targeted_customers * cost_per_customer
        )

        remaining_budget = (

            campaign_budget - estimated_campaign_cost
        )

        coverage = (

            targeted_customers / eligible_customers * 100

            if eligible_customers > 0

            else 0
        )

        budget_target_df = budget_pool.head(

            targeted_customers

        ).copy()

        budget_target_df["estimated_contact_cost"] = (

            cost_per_customer
        )

        budget_target_df["campaign_rank"] = range(

            1,

            len(budget_target_df) + 1
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(

            "Eligible Customers",

            f"{eligible_customers:,}"
        )

        c2.metric(

            "Customers Within Budget",

            f"{targeted_customers:,}"
        )

        c3.metric(

            "Campaign Coverage",

            f"{coverage:.2f}%"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(

            "Available Budget",

            f"₹{campaign_budget:,.2f}"
        )

        c2.metric(

            "Estimated Campaign Cost",

            f"₹{estimated_campaign_cost:,.2f}"
        )

        c3.metric(

            "Remaining Budget",

            f"₹{remaining_budget:,.2f}"
        )

        st.progress(

            min(

                estimated_campaign_cost / campaign_budget,

                1.0

            )

            if campaign_budget > 0

            else 0.0
        )

        # Budget Allocation by Risk Category

        budget_allocation = (

            budget_target_df

            .groupby("predicted_risk_category")

            .size()

            .reindex(risk_order, fill_value=0)

            .reset_index(name="Targeted_Customers")
        )

        budget_allocation["Estimated_Cost"] = (

            budget_allocation["Targeted_Customers"]

            * cost_per_customer
        )

        st.subheader("Budget Allocation by Risk Category")

        fig = px.bar(

            budget_allocation,

            x="predicted_risk_category",

            y="Estimated_Cost",

            color="predicted_risk_category",

            color_discrete_map=risk_colors,

            text="Estimated_Cost",

            title="Retention Campaign Budget Allocation"
        )

        fig.update_traces(

            texttemplate="₹%{text:,.0f}",

            textposition="outside"
        )

        fig.update_layout(

            showlegend=False,

            xaxis_title="Risk Category",

            yaxis_title="Estimated Campaign Cost (INR)"
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )

        st.dataframe(

            budget_allocation,

            use_container_width=True,

            hide_index=True
        )

        st.subheader("Budget-Based Customer Target List")

        st.dataframe(

            budget_target_df[[

                "campaign_rank",

                "customer_id",

                "churn_score_percent",

                "predicted_risk_category",

                "retention_recommendation",

                "estimated_contact_cost"

            ]].head(100),

            use_container_width=True,

            hide_index=True
        )

        st.download_button(

            label="Download Budget-Based Customer List",

            data=budget_target_df.to_csv(index=False),

            file_name="budget_based_retention_customers.csv",

            mime="text/csv",

            disabled=budget_target_df.empty
        )

        st.info(

            "Customers are prioritized using their "

            "model churn scores. This is a risk-based "

            "budget allocation strategy, not a proven "

            "profit-maximizing campaign."
        )

        budget_report = pd.DataFrame({

            "Metric": [

                "Available Budget INR",

                "Contact Cost Per Customer INR",

                "Eligible Customers",

                "Targeted Customers",

                "Estimated Campaign Cost INR",

                "Remaining Budget INR",

                "Campaign Coverage Percent"
            ],

            "Value": [

                campaign_budget,

                cost_per_customer,

                eligible_customers,

                targeted_customers,

                estimated_campaign_cost,

                remaining_budget,

                coverage
            ]
        })

    # ==========================================
    # TAB 5 - Download Reports
    # ==========================================

    with tab5:

        st.subheader("Download Retention Strategy Reports")

        reports = {

            "retention_summary.csv":
                retention_summary,

            "retention_action_timeline.csv":
                timeline_df,

            "retention_recommendation_summary.csv":
                recommendation_summary,

            "retention_campaign_strategies.csv":
                campaign_strategies,

            "customer_retention_action_list.csv":
                action_df[action_columns],

            "retention_campaign_customers.csv":
                campaign_df,

            "retention_budget_report.csv":
                budget_report,

            "retention_budget_allocation.csv":
                budget_allocation,

            "budget_based_retention_customers.csv":
                budget_target_df
        }

        for filename, report in reports.items():

            st.download_button(

                label=f"Download {filename}",

                data=report.to_csv(index=False),

                file_name=filename,

                mime="text/csv",

                key=f"retention_report_{filename}"
            )

        st.divider()

        st.subheader("Complete Priority Customer Report")

        priority_df = df[

            df["predicted_risk_category"]

            .isin(["High", "Medium"])

        ].sort_values(

            "churn_score",

            ascending=False
        )

        st.write(

            f"Total Priority Customers: "

            f"{len(priority_df):,}"
        )

        st.download_button(

            label="Download All Priority Customers",

            data=priority_df.to_csv(index=False),

            file_name="all_priority_customers.csv",

            mime="text/csv"
        )

    st.divider()

    st.caption(

        "HCL GUVI AI/ML Capstone Project | "

        "FinTech Customer Churn Prediction | "

        "Customer Retention Strategy Dashboard"
    )