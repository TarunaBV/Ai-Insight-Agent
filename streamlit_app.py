import streamlit as st
import pandas as pd
import os

from dotenv import load_dotenv
from agent.insight_agent import InsightAgent

from agent.insight_agent import InsightAgent

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash"

def create_dataset_profile(df):

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    date_columns = [
        column
        for column in df.columns
        if pd.api.types.is_datetime64_any_dtype(
            df[column]
        )
    ]

    return {
        "columns": df.columns.tolist(),

        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },

        "numeric_columns": numeric_columns,

        "date_columns": date_columns,

        "total_rows": len(df),

        "sample_records": df.head(5).to_dict(
            orient="records"
        )
    }
# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="InsightAgent",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("📊 InsightAgent")
st.caption("AI-Powered Data Analyst")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.header("Dataset")

    uploaded_file = st.file_uploader(
        "Upload a CSV file",
        type=["csv"]
    )


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if uploaded_file is not None:

    try:
        # Load uploaded dataset
        df = pd.read_csv(uploaded_file)

        # Convert possible date columns
        for column in df.columns:
            column_lower = column.lower()

            # Do not convert numeric columns
            if pd.api.types.is_numeric_dtype(df[column]):
                continue

            date_keywords = [
                "date",
                "timestamp",
                "datetime",
                "created_at",
                "updated_at"
            ]

            if any(keyword in column_lower for keyword in date_keywords):

                converted = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

                # Only convert if enough values are valid dates
                if converted.notna().mean() >= 0.5:
                    df[column] = converted


        # --------------------------------------------------
        # DATASET INFORMATION
        # --------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total Rows",
                len(df)
            )

        with col2:
            st.metric(
                "Total Columns",
                len(df.columns)
            )


        with st.expander("View Dataset"):
            st.dataframe(
                df.head(20),
                use_container_width=True
            )


        # --------------------------------------------------
        # CREATE AGENT
        # --------------------------------------------------

        dataset_profile = create_dataset_profile(df)

        file_id = (
            uploaded_file.name,
            uploaded_file.size
        )

        if (
            "agent" not in st.session_state
            or st.session_state.get("file_id") != file_id
        ):

            st.session_state.agent = InsightAgent(
                api_key=API_KEY,
                model_name=MODEL_NAME,
                df=df,
                dataset_profile=dataset_profile
            )

            st.session_state.file_id = file_id


        # --------------------------------------------------
        # QUESTION INPUT
        # --------------------------------------------------

        st.divider()

        st.subheader("Ask a Question")

        question = st.text_input(
            "Ask anything about your dataset"

        )


        # --------------------------------------------------
        # ANALYZE BUTTON
        # --------------------------------------------------

        if st.button(
            "Analyze",
            type="primary",
            use_container_width=True
        ):

            if not question.strip():

                st.warning(
                    "Please enter a question."
                )

            else:

                with st.spinner("Analyzing dataset..."):

                    answer = st.session_state.agent.ask(question)


                st.divider()

                st.subheader("📊 Insight")

                st.markdown(answer)


    except Exception as e:

        st.error(
            f"Error loading or analyzing the dataset: {e}"
        )


else:

    st.info(
        "👈 Upload a CSV file to start analyzing your data."
    )