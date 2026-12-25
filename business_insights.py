import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from db import fetch_data


BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# Business Insights Dashboard
# ==========================================

def show_business_insights():

    st.header("Business Insights Dashboard")

    st.caption(
        "Customer churn insights, retention opportunities "
        "and estimated financial benefits."
    )

    # ==========================================
    # Load MySQL Data
    # ==========================================

    query = """
        SELECT
            c.customer_id,
            c.age,
            c.region,
            c.employment_type,
            c.app_plan,
            c.annual_income_inr,
            c.account_tenure_months,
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
            r.predicted_risk_category,
            r.retention_priority,
            r.retention_recommendation

        FROM fintech_customers c

        INNER JOIN customer_risk_predictions r

            ON c.customer_id = r.customer_id
    """

    try:

        df = fetch_data(query)

        if df.empty:

            st.warning("No customer records available.")

            return

        st.success(
            f"Successfully loaded {len(df):,} "
            "customer records from MySQL."
        )

    except Exception as e:

        st.error(f"Database error: {e}")

        return

    numeric_columns = [
        "age",
        "annual_income_inr",
        "account_tenure_months",
        "monthly_transactions",
        "monthly_spend_inr",
        "average_balance_inr",
        "failed_payments_6m",
        "support_tickets_6m",
        "days_since_last_login",
        "has_savings_goal",
        "auto_save_enabled",
        "churn_90d",
        "churn_score",
        "churn_score_percent"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # ==========================================
    # Executive Business KPIs
    # ==========================================

    st.subheader("Executive Business KPIs")

    total_customers = len(df)

    churned_customers = int(
        df["churn_90d"].sum()
    )

    retained_customers = (
        total_customers - churned_customers
    )

    churn_rate = (
        churned_customers / total_customers * 100
    )

    retention_rate = 100 - churn_rate

    high_risk_customers = int(
        (
            df["predicted_risk_category"]
            == "High"
        ).sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    c2.metric(
        "Actual Churned Customers",
        f"{churned_customers:,}"
    )

    c3.metric(
        "Actual Churn Rate",
        f"{churn_rate:.2f}%"
    )

    c4.metric(
        "Retention Rate",
        f"{retention_rate:.2f}%"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Non-Churned Customers",
        f"{retained_customers:,}"
    )

    c2.metric(
        "High Risk Customers",
        f"{high_risk_customers:,}"
    )

    c3.metric(
        "Average Account Balance",
        f"₹{df['average_balance_inr'].mean():,.2f}"
    )

    c4.metric(
        "Average Monthly Spend",
        f"₹{df['monthly_spend_inr'].mean():,.2f}"
    )

    st.divider()

    # ==========================================
    # Business Insights Tabs
    # ==========================================

    tab1, tab2, tab3, tab4, tab5 = st.tabs([

        "Customer Insights",

        "Churn Drivers",

        "Financial Impact",

        "Business Recommendations",

        "Download Reports"

    ])

    # ==========================================
    # Helper Function - Churn Summary
    # ==========================================

    def churn_summary(data, column):

        summary = (
            data
            .groupby(column, dropna=False, observed=True)
            .agg(
                Total_Customers=("customer_id", "count"),
                Churned_Customers=("churn_90d", "sum")
            )
            .reset_index()
        )

        summary["Churn_Rate"] = (
            summary["Churned_Customers"]
            / summary["Total_Customers"]
            * 100
        ).round(2)

        summary[column] = (
            summary[column]
            .astype(object)
            .fillna("Unknown")
            .astype(str)
        )

        return summary

    # Prepare Business Summaries

    region_summary = churn_summary(
        df, "region"
    )

    employment_summary = churn_summary(
        df, "employment_type"
    )

    plan_summary = churn_summary(
        df, "app_plan"
    )

    payment_summary = churn_summary(
        df, "failed_payments_6m"
    )

    support_summary = churn_summary(
        df, "support_tickets_6m"
    )

    autosave_summary = churn_summary(
        df, "auto_save_enabled"
    )

    goal_summary = churn_summary(
        df, "has_savings_goal"
    )

    # ==========================================
    # Create Customer Segments
    # ==========================================

    df["tenure_group"] = pd.cut(

        df["account_tenure_months"],

        bins=[
            -1,
            6,
            12,
            24,
            60,
            float("inf")
        ],

        labels=[
            "0-6 Months",
            "7-12 Months",
            "13-24 Months",
            "25-60 Months",
            "Above 60 Months"
        ]
    )

    df["inactivity_group"] = pd.cut(

        df["days_since_last_login"],

        bins=[
            -1,
            7,
            15,
            30,
            60,
            float("inf")
        ],

        labels=[
            "0-7 Days",
            "8-15 Days",
            "16-30 Days",
            "31-60 Days",
            "Above 60 Days"
        ]
    )

    tenure_summary = churn_summary(
        df, "tenure_group"
    )

    inactivity_summary = churn_summary(
        df, "inactivity_group"
    )

    # ==========================================
    # Helper Function - Churn Chart
    # ==========================================

    def show_churn_chart(data, column, title):

        fig = px.bar(

            data,

            x=column,

            y="Churn_Rate",

            color="Churn_Rate",

            color_continuous_scale="Reds",

            text="Churn_Rate",

            hover_data=[
                "Total_Customers",
                "Churned_Customers"
            ],

            title=title
        )

        fig.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside"
        )

        fig.update_layout(
            xaxis_title=column.replace("_", " ").title(),
            yaxis_title="Actual Churn Rate (%)",
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ==========================================
    # TAB 1 - Customer Insights
    # ==========================================

    with tab1:

        st.subheader("Customer Churn Overview")

        customer_status = pd.DataFrame({

            "Status": [
                "Non-Churned",
                "Churned"
            ],

            "Customers": [
                retained_customers,
                churned_customers
            ]
        })

        fig = px.pie(

            customer_status,

            names="Status",

            values="Customers",

            hole=0.45,

            color="Status",

            color_discrete_map={
                "Non-Churned": "#28A745",
                "Churned": "#DC3545"
            },

            title="Actual Customer Churn Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        col1, col2 = st.columns(2)

        with col1:

            show_churn_chart(
                region_summary,
                "region",
                "Region-wise Churn Rate"
            )

        with col2:

            show_churn_chart(
                employment_summary,
                "employment_type",
                "Employment-wise Churn Rate"
            )

        show_churn_chart(
            plan_summary,
            "app_plan",
            "Subscription Plan-wise Churn Rate"
        )

        st.subheader("Region Business Analysis")

        st.dataframe(
            region_summary,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Subscription Plan Analysis")

        st.dataframe(
            plan_summary,
            use_container_width=True,
            hide_index=True
        )

    # ==========================================
    # TAB 2 - Churn Drivers
    # ==========================================

    with tab2:

        st.subheader("Customer Churn Drivers")

        st.caption(
            "These charts show observed associations "
            "with churn, not proven causal relationships."
        )

        col1, col2 = st.columns(2)

        with col1:

            show_churn_chart(
                payment_summary,
                "failed_payments_6m",
                "Failed Payments and Churn"
            )

        with col2:

            show_churn_chart(
                support_summary,
                "support_tickets_6m",
                "Support Tickets and Churn"
            )

        col1, col2 = st.columns(2)

        with col1:

            show_churn_chart(
                tenure_summary,
                "tenure_group",
                "Account Tenure and Churn"
            )

        with col2:

            show_churn_chart(
                inactivity_summary,
                "inactivity_group",
                "Customer Inactivity and Churn"
            )

        col1, col2 = st.columns(2)

        with col1:

            show_churn_chart(
                autosave_summary,
                "auto_save_enabled",
                "Auto-Save Adoption and Churn"
            )

        with col2:

            show_churn_chart(
                goal_summary,
                "has_savings_goal",
                "Savings Goal and Churn"
            )

        st.caption(
            "Auto-save and savings goal: "
            "0 = No, 1 = Yes."
        )

        # Verified Extra Trees Feature Importance

        st.subheader("Machine Learning Feature Importance")

        importance_df = pd.DataFrame({

            "Feature": [
                "Failed Payments",
                "Account Tenure",
                "Support Tickets",
                "Auto-Save Enabled",
                "Monthly Transactions",
                "Days Since Last Login",
                "Has Savings Goal"
            ],

            "Importance": [
                39.0581,
                23.0034,
                22.6397,
                6.4453,
                2.1603,
                1.4034,
                0.9905
            ]
        })

        fig = px.bar(

            importance_df.sort_values("Importance"),

            x="Importance",

            y="Feature",

            orientation="h",

            color="Importance",

            color_continuous_scale="Blues",

            text="Importance",

            title="Top Extra Trees Feature Importances"
        )

        fig.update_traces(
            texttemplate="%{text:.2f}%"
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Feature Importance (%)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.info(
            "Failed payments, account tenure and "
            "support tickets are the three most "
            "important features in the selected model."
        )

        st.caption(
            "Feature importance measures model usage, "
            "not the causal effect of a feature."
        )

    # ==========================================
    # TAB 3 - Financial Impact
    # ==========================================

    with tab3:

        st.subheader("Retention Campaign Financial Impact")

        st.caption(
            "Based on the independent Phase 8 "
            "test dataset of 20,000 customers."
        )

        # Verified Phase 8 Confusion Matrix

        TP = 357
        FP = 1738
        FN = 643
        TN = 17262

        actual_churners = TP + FN

        targeted_customers = TP + FP

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Test Customers",
            f"{TP + FP + FN + TN:,}"
        )

        c2.metric(
            "Customers Targeted",
            f"{targeted_customers:,}"
        )

        c3.metric(
            "Actual Churners Identified",
            f"{TP:,}"
        )

        st.divider()

        st.subheader("Interactive Business Cost Calculator")

        col1, col2, col3 = st.columns(3)

        with col1:

            contact_cost = st.number_input(

                "Retention Contact Cost (₹)",

                min_value=0.0,

                value=100.0,

                step=10.0
            )

        with col2:

            churn_loss = st.number_input(

                "Estimated Loss per Churn (₹)",

                min_value=0.0,

                value=1000.0,

                step=100.0
            )

        with col3:

            success_rate = st.slider(

                "Retention Success Rate (%)",

                min_value=0,

                max_value=100,

                value=100,

                step=5
            )

        success_fraction = success_rate / 100

        expected_retained = (
            TP * success_fraction
        )

        # Baseline without Retention Campaign

        baseline_cost = (
            actual_churners * churn_loss
        )

        # Retention Campaign Cost

        campaign_cost = (
            targeted_customers * contact_cost
        )

        # Remaining Churn Loss

        remaining_churn_loss = (

            actual_churners - expected_retained

        ) * churn_loss

        model_total_cost = (

            campaign_cost + remaining_churn_loss
        )

        gross_avoided_loss = (

            expected_retained * churn_loss
        )

        net_savings = (

            baseline_cost - model_total_cost
        )

        savings_percent = (

            net_savings / baseline_cost * 100

            if baseline_cost > 0

            else 0
        )

        roi = (

            net_savings / campaign_cost * 100

            if campaign_cost > 0

            else None
        )

        break_even_rate = (

            campaign_cost / (TP * churn_loss) * 100

            if TP * churn_loss > 0

            else None
        )

        st.divider()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Baseline Churn Loss",
            f"₹{baseline_cost:,.0f}"
        )

        c2.metric(
            "Model-Based Total Cost",
            f"₹{model_total_cost:,.0f}"
        )

        c3.metric(
            "Estimated Net Savings",
            f"₹{net_savings:,.0f}"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Campaign Cost",
            f"₹{campaign_cost:,.0f}"
        )

        c2.metric(
            "Cost Reduction",
            f"{savings_percent:.2f}%"
        )

        c3.metric(
            "Estimated Campaign ROI",
            f"{roi:.2f}%"
            if roi is not None
            else "N/A"
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Expected Customers Retained",
            f"{expected_retained:,.1f}"
        )

        c2.metric(
            "Break-Even Retention Rate",
            f"{break_even_rate:.2f}%"
            if break_even_rate is not None
            else "N/A"
        )

        if net_savings > 0:

            st.success(
                f"Estimated positive financial benefit: "
                f"₹{net_savings:,.2f}"
            )

        elif net_savings < 0:

            st.warning(
                "Under the selected assumptions, "
                "campaign costs exceed estimated benefits."
            )

        else:

            st.info(
                "The campaign has reached break-even."
            )

        # Financial Cost Comparison

        financial_df = pd.DataFrame({

            "Scenario": [
                "Without Model",
                "With Model"
            ],

            "Total Cost": [
                baseline_cost,
                model_total_cost
            ]
        })

        fig = px.bar(

            financial_df,

            x="Scenario",

            y="Total Cost",

            color="Scenario",

            text="Total Cost",

            color_discrete_map={
                "Without Model": "#DC3545",
                "With Model": "#28A745"
            },

            title="Business Cost Comparison"
        )

        fig.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside"
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="Estimated Cost (₹)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Financial Breakdown

        cost_breakdown = pd.DataFrame({

            "Cost Component": [
                "Retention Campaign Cost",
                "Remaining Churn Loss"
            ],

            "Amount": [
                campaign_cost,
                remaining_churn_loss
            ]
        })

        fig = px.pie(

            cost_breakdown,

            names="Cost Component",

            values="Amount",

            hole=0.4,

            title="Model-Based Cost Breakdown"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.warning(
            "These financial results are scenario "
            "estimates, not actual realized savings. "
            "The default 100% retention success rate "
            "is an optimistic assumption used in Phase 8."
        )

        financial_report = pd.DataFrame({

            "Metric": [

                "Test Customers",

                "Actual Churners",

                "Targeted Customers",

                "True Positives",

                "False Positives",

                "False Negatives",

                "True Negatives",

                "Contact Cost INR",

                "Loss Per Churn INR",

                "Retention Success Rate Percent",

                "Baseline Cost INR",

                "Campaign Cost INR",

                "Remaining Churn Loss INR",

                "Model Total Cost INR",

                "Gross Avoided Loss INR",

                "Estimated Net Savings INR",

                "Cost Reduction Percent",

                "Estimated ROI Percent",

                "Break Even Retention Rate Percent"
            ],

            "Value": [

                TP + FP + FN + TN,

                actual_churners,

                targeted_customers,

                TP,

                FP,

                FN,

                TN,

                contact_cost,

                churn_loss,

                success_rate,

                baseline_cost,

                campaign_cost,

                remaining_churn_loss,

                model_total_cost,

                gross_avoided_loss,

                net_savings,

                savings_percent,

                roi,

                break_even_rate
            ]
        })

        st.subheader("Financial Impact Report")

        st.dataframe(
            financial_report,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(

            label="Download Financial Impact Report",

            data=financial_report.to_csv(index=False),

            file_name="financial_impact_report.csv",

            mime="text/csv"
        )

    # ==========================================
    # TAB 4 - Business Recommendations
    # ==========================================

    with tab4:

        st.subheader("Actionable Business Recommendations")

        recommendations = pd.DataFrame({

            "Business Area": [

                "Payment Reliability",

                "Customer Support",

                "Customer Onboarding",

                "Auto-Save Adoption",

                "Customer Engagement",

                "Savings Goals",

                "High Risk Customers",

                "Model Monitoring"
            ],

            "Business Recommendation": [

                "Identify and resolve repeated "
                "payment failures.",

                "Prioritize customers with repeated "
                "support tickets.",

                "Improve onboarding for customers "
                "with short account tenure.",

                "Encourage customers to enable "
                "automatic savings.",

                "Send personalized re-engagement "
                "notifications to inactive customers.",

                "Encourage personalized savings goals.",

                "Prioritize high-risk customers "
                "for retention outreach.",

                "Monitor model performance, data drift "
                "and campaign effectiveness."
            ],

            "Priority": [

                "High",

                "High",

                "High",

                "Medium",

                "Medium",

                "Medium",

                "High",

                "High"
            ],

            "Responsible Team": [

                "Payment Operations",

                "Customer Support",

                "Customer Success",

                "Product Team",

                "Marketing Team",

                "Product Team",

                "Retention Team",

                "Data Science Team"
            ]
        })

        st.dataframe(
            recommendations,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Customer Retention Opportunities")

        action_summary = (

            df[
                df["predicted_risk_category"]
                .isin(["High", "Medium"])
            ]["retention_recommendation"]

            .fillna("Not Available")

            .value_counts()

            .reset_index()
        )

        action_summary.columns = [

            "Retention_Action",

            "Total_Customers"
        ]

        fig = px.bar(

            action_summary,

            x="Total_Customers",

            y="Retention_Action",

            orientation="h",

            text="Total_Customers",

            title="Recommended Retention Opportunities"
        )

        fig.update_layout(

            height=450,

            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Suggested Business Action Plan")

        st.error(
            "Priority 1: High Risk Customers - "
            "Initiate retention review within 24 hours."
        )

        st.warning(
            "Priority 2: Medium Risk Customers - "
            "Initiate preventive engagement within 7 days."
        )

        st.success(
            "Priority 3: Low Risk Customers - "
            "Continue regular engagement within 30 days."
        )

        st.download_button(

            label="Download Business Recommendations",

            data=recommendations.to_csv(index=False),

            file_name="business_recommendations.csv",

            mime="text/csv"
        )

    # ==========================================
    # TAB 5 - Download Reports
    # ==========================================

    with tab5:

        st.subheader("Download Business Analysis Reports")

        business_reports = {

            "region_business_analysis.csv":
                region_summary,

            "employment_business_analysis.csv":
                employment_summary,

            "plan_business_analysis.csv":
                plan_summary,

            "payment_failure_analysis.csv":
                payment_summary,

            "support_ticket_analysis.csv":
                support_summary,

            "account_tenure_analysis.csv":
                tenure_summary,

            "customer_inactivity_analysis.csv":
                inactivity_summary,

            "autosave_analysis.csv":
                autosave_summary,

            "savings_goal_analysis.csv":
                goal_summary,

            "business_recommendations.csv":
                recommendations,

            "financial_impact_report.csv":
                financial_report
        }

        for filename, report in business_reports.items():

            st.download_button(

                label=f"Download {filename}",

                data=report.to_csv(index=False),

                file_name=filename,

                mime="text/csv",

                key=f"business_download_{filename}"
            )

        st.divider()

        st.subheader("Existing Phase 10 Business Reports")

        candidate_folders = [

            BASE_DIR / "fintech_business_artifacts",

            BASE_DIR / "business_artifacts"
        ]

        business_dir = next(

            (
                folder
                for folder in candidate_folders
                if folder.is_dir()
            ),

            None
        )

        if business_dir is not None:

            csv_files = sorted(
                business_dir.glob("*.csv")
            )

            if csv_files:

                for file in csv_files:

                    st.download_button(

                        label=f"Download {file.name}",

                        data=file.read_bytes(),

                        file_name=file.name,

                        mime="text/csv",

                        key=f"existing_{file.name}"
                    )

            else:

                st.info(
                    "No CSV reports found in "
                    "the business artifacts folder."
                )

        else:

            st.info(
                "Existing Phase 10 business artifacts "
                "folder was not found. "
                "Generated reports remain available above."
            )

    st.divider()

    st.caption(
        "HCL GUVI AI/ML Capstone Project | "
        "FinTech Customer Churn Prediction | "
        "Business Insights Dashboard"
    )