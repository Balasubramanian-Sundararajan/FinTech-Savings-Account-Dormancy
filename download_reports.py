import streamlit as st
import pandas as pd
import io
import zipfile

from pathlib import Path
from db import fetch_data


BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# Project Report Categories
# ==========================================

REPORT_CATEGORIES = {

    "Data Cleaning and Preprocessing": [
        "fintech_cleaning_artifacts",
        "cleaning_artifacts",
        "preprocessing_artifacts",
        "fintech_preprocessing_artifacts"
    ],

    "Exploratory Data Analysis": [
        "fintech_eda_artifacts",
        "eda_artifacts"
    ],

    "Feature Engineering": [
        "fintech_feature_artifacts",
        "feature_artifacts",
        "feature_engineering_artifacts"
    ],

    "Machine Learning Model": [
        "fintech_model_artifacts",
        "model_artifacts"
    ],

    "Model Evaluation": [
        "fintech_evaluation_artifacts",
        "evaluation_artifacts"
    ],

    "Threshold Optimization": [
        "fintech_threshold_artifacts",
        "threshold_artifacts"
    ],

    "Customer Risk Prediction": [
        "fintech_risk_artifacts",
        "risk_artifacts"
    ],

    "Business Insights": [
        "fintech_business_artifacts",
        "business_artifacts"
    ],

    "Retention Strategy": [
        "fintech_retention_artifacts",
        "retention_artifacts"
    ]
}


# ==========================================
# Supported File Types
# ==========================================

ALLOWED_EXTENSIONS = {

    ".csv",
    ".xlsx",
    ".json",
    ".png",
    ".jpg",
    ".jpeg",
    ".pdf",
    ".txt",
    ".md",
    ".pkl",
    ".joblib"
}


MIME_TYPES = {

    ".csv": "text/csv",

    ".xlsx":
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet",

    ".json": "application/json",

    ".png": "image/png",

    ".jpg": "image/jpeg",

    ".jpeg": "image/jpeg",

    ".pdf": "application/pdf",

    ".txt": "text/plain",

    ".md": "text/markdown",

    ".pkl": "application/octet-stream",

    ".joblib": "application/octet-stream"
}


# ==========================================
# Find Available Report Files
# ==========================================

def get_report_files(folder_names):

    files = []

    for folder_name in folder_names:

        folder = BASE_DIR / folder_name

        if not folder.is_dir():
            continue

        for file in folder.rglob("*"):

            if not file.is_file():
                continue

            if file.is_symlink():
                continue

            if not file.resolve().is_relative_to(BASE_DIR):
                continue

            if file.suffix.lower() not in ALLOWED_EXTENSIONS:
                continue

            if any(
                part.startswith(".")
                for part in file.relative_to(BASE_DIR).parts
            ):
                continue

            files.append(file)

    return sorted(set(files))


# ==========================================
# Format File Size
# ==========================================

def format_file_size(size):

    if size < 1024:

        return f"{size} B"

    elif size < 1024 * 1024:

        return f"{size / 1024:.2f} KB"

    else:

        return f"{size / (1024 * 1024):.2f} MB"


# ==========================================
# Create ZIP File
# ==========================================

def create_zip_file(files):

    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(

        zip_buffer,

        mode="w",

        compression=zipfile.ZIP_DEFLATED

    ) as zip_file:

        for file in sorted(set(files)):

            if file.is_file():

                relative_path = file.relative_to(
                    BASE_DIR
                )

                zip_file.write(

                    file,

                    arcname=str(relative_path)
                )

    return zip_buffer.getvalue()


# ==========================================
# Main Download Reports Dashboard
# ==========================================

def show_download_reports():

    st.header("Project Download Reports")

    st.caption(
        "Centralized access to project reports, "
        "machine learning artifacts and customer data."
    )

    # ==========================================
    # Discover Project Reports
    # ==========================================

    category_files = {}

    all_files = []

    for category, folders in REPORT_CATEGORIES.items():

        files = get_report_files(folders)

        category_files[category] = files

        all_files.extend(files)

    all_files = sorted(set(all_files))

    available_categories = sum(

        bool(files)

        for files in category_files.values()
    )

    total_size = sum(

        file.stat().st_size

        for file in all_files
    )

    csv_count = sum(

        file.suffix.lower() == ".csv"

        for file in all_files
    )

    model_count = sum(

        file.suffix.lower() in [".pkl", ".joblib"]

        for file in all_files
    )

    # ==========================================
    # Download Dashboard KPIs
    # ==========================================

    st.subheader("Project Reports Overview")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Available Categories",
        available_categories
    )

    c2.metric(
        "Total Files",
        len(all_files)
    )

    c3.metric(
        "CSV Reports",
        csv_count
    )

    c4.metric(
        "Model Files",
        model_count
    )

    c5.metric(
        "Total File Size",
        format_file_size(total_size)
    )

    st.divider()

    # ==========================================
    # Dashboard Tabs
    # ==========================================

    tab1, tab2, tab3, tab4, tab5 = st.tabs([

        "Project Reports",

        "Report Preview",

        "MySQL Data Export",

        "Model Artifacts",

        "Complete ZIP Download"
    ])

    # ==========================================
    # TAB 1 - Project Reports
    # ==========================================

    with tab1:

        st.subheader("Download Reports by Category")

        for category, files in category_files.items():

            with st.expander(

                f"{category} ({len(files)} files)"
            ):

                if not files:

                    st.info(
                        "No report files found "
                        "for this category."
                    )

                    st.caption(
                        "Expected folders: "
                        + ", ".join(
                            REPORT_CATEGORIES[category]
                        )
                    )

                    continue

                category_size = sum(

                    file.stat().st_size

                    for file in files
                )

                st.write(
                    f"Total files: {len(files)}"
                )

                st.write(
                    "Total size: "
                    + format_file_size(category_size)
                )

                for file in files:

                    col1, col2, col3 = st.columns(
                        [5, 2, 2]
                    )

                    relative_path = file.relative_to(
                        BASE_DIR
                    ).as_posix()

                    with col1:

                        st.write(file.name)

                        st.caption(
                            str(
                                file.parent.relative_to(
                                    BASE_DIR
                                )
                            )
                        )

                    with col2:

                        st.caption(
                            format_file_size(
                                file.stat().st_size
                            )
                        )

                    with col3:

                        st.download_button(

                            label="Download",

                            data=file.read_bytes(),

                            file_name=file.name,

                            mime=MIME_TYPES.get(
                                file.suffix.lower(),
                                "application/octet-stream"
                            ),

                            key=(
                                f"report_{category}_"
                                f"{relative_path}"
                            )
                        )

                st.divider()

                zip_name = (

                    category.lower()

                    .replace(" ", "_")

                    + ".zip"
                )

                if st.button(

                    f"Prepare {category} ZIP",

                    key=f"prepare_{category}"
                ):

                    st.session_state[
                        f"zip_{category}"
                    ] = create_zip_file(files)

                if f"zip_{category}" in st.session_state:

                    st.download_button(

                        label=f"Download All {category} Files",

                        data=st.session_state[
                            f"zip_{category}"
                        ],

                        file_name=zip_name,

                        mime="application/zip",

                        key=f"download_zip_{category}"
                    )

    # ==========================================
    # TAB 2 - Report Preview
    # ==========================================

    with tab2:

        st.subheader("Preview Project Reports")

        preview_files = [

            file

            for file in all_files

            if file.suffix.lower() in [

                ".csv",

                ".json",

                ".txt",

                ".md",

                ".png",

                ".jpg",

                ".jpeg"
            ]
        ]

        if not preview_files:

            st.info(
                "No supported preview files available."
            )

        else:

            selected_file = st.selectbox(

                "Select Report File",

                options=preview_files,

                format_func=lambda file: str(
                    file.relative_to(BASE_DIR)
                )
            )

            st.write(
                f"File Name: {selected_file.name}"
            )

            st.write(

                "File Size: "

                + format_file_size(
                    selected_file.stat().st_size
                )
            )

            try:

                extension = selected_file.suffix.lower()

                if extension == ".csv":

                    preview_rows = st.selectbox(

                        "Number of Preview Rows",

                        [10, 50, 100, 500, 1000],

                        index=2
                    )

                    preview_df = pd.read_csv(

                        selected_file,

                        nrows=preview_rows
                    )

                    c1, c2 = st.columns(2)

                    c1.metric(

                        "Preview Rows",

                        len(preview_df)
                    )

                    c2.metric(

                        "Columns",

                        len(preview_df.columns)
                    )

                    st.dataframe(

                        preview_df,

                        use_container_width=True,

                        hide_index=True
                    )

                    with st.expander("Column Information"):

                        column_info = pd.DataFrame({

                            "Column":
                                preview_df.columns,

                            "Data Type":
                                preview_df.dtypes
                                .astype(str).values
                        })

                        st.dataframe(

                            column_info,

                            use_container_width=True,

                            hide_index=True
                        )

                elif extension == ".json":

                    st.code(

                        selected_file.read_text(
                            encoding="utf-8"
                        ),

                        language="json"
                    )

                elif extension in [".txt", ".md"]:

                    st.text(

                        selected_file.read_text(
                            encoding="utf-8"
                        )[:20000]
                    )

                elif extension in [
                    ".png", ".jpg", ".jpeg"
                ]:

                    st.image(
                        str(selected_file)
                    )

                st.download_button(

                    label="Download Selected Report",

                    data=selected_file.read_bytes(),

                    file_name=selected_file.name,

                    mime=MIME_TYPES.get(

                        extension,

                        "application/octet-stream"
                    ),

                    key="selected_report_download"
                )

            except Exception as e:

                st.error(
                    f"Unable to preview report: {e}"
                )

    # ==========================================
    # TAB 3 - MySQL Data Export
    # ==========================================

    with tab3:

        st.subheader("Export MySQL Customer Data")

        st.caption(
            "Download customer data and risk predictions "
            "directly from the fintech_db database."
        )

        export_options = {

            "Complete Customer Dataset": (

                """
                SELECT *
                FROM fintech_customers
                """,

                "fintech_customers.csv"
            ),

            "Complete Risk Predictions": (

                """
                SELECT *
                FROM customer_risk_predictions
                """,

                "customer_risk_predictions.csv"
            ),

            "High Risk Customers": (

                """
                SELECT *
                FROM customer_risk_predictions
                WHERE predicted_risk_category = 'High'
                ORDER BY churn_score DESC
                """,

                "high_risk_customers.csv"
            ),

            "Medium Risk Customers": (

                """
                SELECT *
                FROM customer_risk_predictions
                WHERE predicted_risk_category = 'Medium'
                ORDER BY churn_score DESC
                """,

                "medium_risk_customers.csv"
            ),

            "Low Risk Customers": (

                """
                SELECT *
                FROM customer_risk_predictions
                WHERE predicted_risk_category = 'Low'
                ORDER BY churn_score DESC
                """,

                "low_risk_customers.csv"
            ),

            "Priority Retention Customers": (

                """
                SELECT *
                FROM customer_risk_predictions
                WHERE predicted_risk_category
                    IN ('High', 'Medium')
                ORDER BY churn_score DESC
                """,

                "priority_retention_customers.csv"
            ),

            "Customer Risk Summary": (

                """
                SELECT
                    predicted_risk_category,
                    COUNT(*) AS total_customers,
                    ROUND(
                        AVG(churn_score_percent), 2
                    ) AS average_churn_score_percent
                FROM customer_risk_predictions
                GROUP BY predicted_risk_category
                """,

                "mysql_risk_summary.csv"
            ),

            "Customer Churn Summary": (

                """
                SELECT
                    COUNT(*) AS total_customers,
                    SUM(churn_90d) AS churned_customers,
                    COUNT(*) - SUM(churn_90d)
                        AS non_churned_customers,
                    ROUND(
                        AVG(churn_90d) * 100, 2
                    ) AS churn_rate
                FROM fintech_customers
                """,

                "mysql_churn_summary.csv"
            ),

            "Combined Customer and Risk Report": (

                """
                SELECT
                    c.customer_id,
                    c.age,
                    c.region,
                    c.employment_type,
                    c.app_plan,
                    c.account_tenure_months,
                    c.average_balance_inr,
                    c.failed_payments_6m,
                    c.support_tickets_6m,
                    c.days_since_last_login,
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
                ORDER BY r.churn_score DESC
                """,

                "combined_customer_risk_report.csv"
            )
        }

        selected_export = st.selectbox(

            "Select MySQL Report",

            options=list(export_options.keys()),

            key="mysql_export_selection"
        )

        query, filename = export_options[
            selected_export
        ]

        with st.expander("View SQL Query"):

            st.code(

                query,

                language="sql"
            )

        if st.button(

            "Generate MySQL Report",

            type="primary"
        ):

            st.session_state.pop(
                "mysql_export_result", None
            )

            try:

                with st.spinner(
                    "Loading data from MySQL..."
                ):

                    export_df = fetch_data(query)

                st.session_state[
                    "mysql_export_result"
                ] = {

                    "selection": selected_export,

                    "filename": filename,

                    "data": export_df
                }

            except Exception as e:

                st.error(
                    f"Database export failed: {e}"
                )

        result = st.session_state.get(
            "mysql_export_result"
        )

        if (

            result is not None

            and result["selection"] == selected_export

        ):

            export_df = result["data"]

            st.success(
                "MySQL report generated successfully."
            )

            c1, c2 = st.columns(2)

            c1.metric(

                "Total Records",

                f"{len(export_df):,}"
            )

            c2.metric(

                "Total Columns",

                len(export_df.columns)
            )

            st.dataframe(

                export_df.head(100),

                use_container_width=True,

                hide_index=True
            )

            st.download_button(

                label="Download MySQL CSV Report",

                data=export_df.to_csv(index=False),

                file_name=result["filename"],

                mime="text/csv"
            )

    # ==========================================
    # TAB 4 - Model Artifacts
    # ==========================================

    with tab4:

        st.subheader("Machine Learning Model Artifacts")

        model_files = [

            file

            for file in all_files

            if file.suffix.lower() in [

                ".pkl",

                ".joblib"
            ]
        ]

        config_files = [

            file

            for file in all_files

            if file.suffix.lower() == ".json"
        ]

        st.write(
            f"Available model files: {len(model_files)}"
        )

        for file in model_files:

            col1, col2 = st.columns([4, 2])

            with col1:

                st.write(file.name)

                st.caption(

                    str(file.relative_to(BASE_DIR))

                    + " | "

                    + format_file_size(
                        file.stat().st_size
                    )
                )

            with col2:

                st.download_button(

                    label="Download Model",

                    data=file.read_bytes(),

                    file_name=file.name,

                    mime="application/octet-stream",

                    key=(
                        "model_"
                        + str(file.relative_to(BASE_DIR))
                    )
                )

        st.divider()

        st.subheader("Model Configuration Files")

        for file in config_files:

            with st.expander(
                str(file.relative_to(BASE_DIR))
            ):

                try:

                    st.code(

                        file.read_text(
                            encoding="utf-8"
                        ),

                        language="json"
                    )

                    st.download_button(

                        label="Download Configuration",

                        data=file.read_bytes(),

                        file_name=file.name,

                        mime="application/json",

                        key=(
                            "config_"
                            + str(
                                file.relative_to(BASE_DIR)
                            )
                        )
                    )

                except Exception as e:

                    st.error(
                        f"Unable to read configuration: {e}"
                    )

        st.info(
            "The final trained model was created using "
            "scikit-learn version 1.6.1. "
            "Use compatible package versions when "
            "loading the saved model."
        )

        st.warning(
            "Only load trusted pickle and joblib files. "
            "These files can execute code when loaded."
        )

    # ==========================================
    # TAB 5 - Complete ZIP Download
    # ==========================================

    with tab5:

        st.subheader("Complete Project Reports Download")

        st.write(
            "Select the report categories to include "
            "in the downloadable ZIP archive."
        )

        available_options = [

            category

            for category, files in category_files.items()

            if files
        ]

        selected_categories = st.multiselect(

            "Select Report Categories",

            options=available_options,

            default=available_options
        )

        selected_files = []

        for category in selected_categories:

            selected_files.extend(
                category_files[category]
            )

        selected_files = sorted(set(selected_files))

        selected_size = sum(

            file.stat().st_size

            for file in selected_files
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(

            "Selected Categories",

            len(selected_categories)
        )

        c2.metric(

            "Selected Files",

            len(selected_files)
        )

        c3.metric(

            "Uncompressed Size",

            format_file_size(selected_size)
        )

        manifest = pd.DataFrame([

            {

                "File Name": file.name,

                "Relative Path": str(
                    file.relative_to(BASE_DIR)
                ),

                "File Size": format_file_size(
                    file.stat().st_size
                ),

                "File Type": file.suffix.lower()
            }

            for file in selected_files

        ])

        st.subheader("ZIP File Contents")

        st.dataframe(

            manifest,

            use_container_width=True,

            hide_index=True
        )

        selection_key = tuple(

            str(file.relative_to(BASE_DIR))

            for file in selected_files
        )

        if st.button(

            "Generate Complete Reports ZIP",

            type="primary",

            disabled=not selected_files
        ):

            try:

                with st.spinner(
                    "Creating ZIP archive..."
                ):

                    zip_data = create_zip_file(
                        selected_files
                    )

                st.session_state[
                    "complete_reports_zip"
                ] = {

                    "selection": selection_key,

                    "data": zip_data
                }

            except Exception as e:

                st.error(
                    f"Unable to create ZIP file: {e}"
                )

        zip_result = st.session_state.get(
            "complete_reports_zip"
        )

        if (

            zip_result is not None

            and zip_result["selection"] == selection_key

        ):

            st.success(
                "Complete reports ZIP generated successfully."
            )

            st.download_button(

                label="Download Complete FinTech Reports ZIP",

                data=zip_result["data"],

                file_name="fintech_complete_reports.zip",

                mime="application/zip"
            )

        st.download_button(

            label="Download Project File Manifest",

            data=manifest.to_csv(index=False),

            file_name="project_file_manifest.csv",

            mime="text/csv",

            disabled=not selected_files
        )

        st.info(
            "The archive includes selected artifact files "
            "only. Application source code, database dumps, "
            "virtual environments and database credentials "
            "are not included automatically."
        )

    st.divider()

    st.caption(
        "HCL GUVI AI/ML Capstone Project | "
        "FinTech Savings Account Dormancy and "
        "Customer Churn Prediction"
    )