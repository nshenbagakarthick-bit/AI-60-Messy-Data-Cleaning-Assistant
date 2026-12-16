import os
import json
import re

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from cleaning_engine import (
    validate_csv,
    profile_data,
    quality_score,
    apply_rule,
    make_cleaning_log,
)

load_dotenv()

st.set_page_config(
    page_title="AI Data Cleaning Assistant",
    page_icon="🧹",
    layout="wide",
)

st.title("🧹 AI Messy Data Cleaning Assistant")
st.write(
    "Upload a messy CSV, review AI cleaning suggestions, "
    "and approve the changes before applying them."
)

SUPPORTED_RULES = {
    "trim_title",
    "trim_whitespace",
    "normalize_phone",
    "normalize_email",
    "standardize_city",
    "normalize_date",
    "drop_duplicates",
}


def get_api_key():
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_key = ""

    return secret_key or os.getenv("GROQ_API_KEY", "")


def get_model():
    try:
        secret_model = st.secrets.get("GROQ_MODEL", "")
    except Exception:
        secret_model = ""

    return secret_model or os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile",
    )


def get_ai_suggestions(df):
    api_key = get_api_key()

    if not api_key:
        st.error(
            "Groq API key not found. Add GROQ_API_KEY to your .env file."
        )
        return []

    try:
        client = Groq(api_key=api_key)

        # Send only column names and a small sample, never the full CSV.
        sample = df.head(5).fillna("").to_dict(orient="records")

        prompt_path = os.path.join(
            "prompts",
            "cleaning_prompt.txt",
        )

        with open(prompt_path, "r", encoding="utf-8") as file:
            instructions = file.read()

        response = client.chat.completions.create(
            model=get_model(),
            messages=[
                {
                    "role": "system",
                    "content": instructions,
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "columns": list(df.columns),
                        "sample_rows": sample,
                    }),
                },
            ],
            temperature=0.2,
        )

        content = response.choices[0].message.content.strip()

        # Extract JSON if the model includes code fences.
        content = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            content,
            flags=re.IGNORECASE,
        )

        suggestions = json.loads(content)

        if not isinstance(suggestions, list):
            raise ValueError("AI response must be a JSON list.")

        valid_suggestions = []

        for item in suggestions:
            if not isinstance(item, dict):
                continue

            column = item.get("column")
            fix = item.get("fix")

            if fix not in SUPPORTED_RULES:
                continue

            if fix != "drop_duplicates" and column not in df.columns:
                continue

            valid_suggestions.append(item)

        return valid_suggestions

    except json.JSONDecodeError:
        st.error("The AI returned invalid JSON. Please try again.")
    except Exception as error:
        st.error(f"Could not get AI suggestions: {error}")

    return []


if "cleaned_df" not in st.session_state:
    st.session_state.cleaned_df = None

if "cleaning_logs" not in st.session_state:
    st.session_state.cleaning_logs = []

if "suggestions" not in st.session_state:
    st.session_state.suggestions = []

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"],
)

if uploaded_file is not None:
    try:
        original_df = pd.read_csv(uploaded_file)

        st.subheader("1. Dataset Preview")
        st.dataframe(original_df.head(10), use_container_width=True)

        try:
            validate_csv(original_df)
            st.success("CSV validation successful.")
        except ValueError as error:
            st.error(str(error))
            st.stop()

        st.subheader("2. Data Quality Report")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Rows", len(original_df))

        with col2:
            st.metric("Total Columns", len(original_df.columns))

        with col3:
            st.metric(
                "Quality Score",
                f"{quality_score(original_df)}%",
            )

        st.write("Column Profile")
        st.dataframe(
            profile_data(original_df),
            use_container_width=True,
        )

        st.subheader("3. AI Cleaning Suggestions")

        if st.button("Generate AI Suggestions"):
            with st.spinner("Analysing a small sample of your data..."):
                st.session_state.suggestions = get_ai_suggestions(
                    original_df
                )

        suggestions = st.session_state.suggestions

        if suggestions:
            st.write(
                "Review the suggestions below. "
                "Only selected suggestions will be applied."
            )

            approved = []

            for index, suggestion in enumerate(suggestions):
                column = suggestion.get("column", "Dataset")
                issue = suggestion.get("issue", "Not specified")
                fix = suggestion.get("fix", "")
                before = suggestion.get("example_before", "")
                after = suggestion.get("example_after", "")

                st.markdown(f"**Suggestion {index + 1}: {column}**")
                st.write("Issue:", issue)
                st.write("Suggested fix:", fix)
                st.write("Example before:", before)
                st.write("Example after:", after)

                if st.checkbox(
                    "Approve this cleaning rule",
                    key=f"approve_{index}",
                ):
                    approved.append(suggestion)

                st.divider()

            if st.button("Apply Approved Cleaning Rules"):
                cleaned = original_df.copy()
                logs = []

                try:
                    for suggestion in approved:
                        cleaned, log = apply_rule(
                            cleaned,
                            suggestion.get("column", "Dataset"),
                            suggestion["fix"],
                        )
                        logs.append(log)

                    st.session_state.cleaned_df = cleaned
                    st.session_state.cleaning_logs = logs

                    st.success("Approved cleaning rules applied!")

                except Exception as error:
                    st.error(f"Cleaning failed: {error}")

        elif st.session_state.suggestions == []:
            st.info("Generate AI suggestions to continue.")

        cleaned_df = st.session_state.cleaned_df

        if cleaned_df is not None:
            st.subheader("4. Before and After Comparison")

            before_col, after_col = st.columns(2)

            with before_col:
                st.write("Original Data")
                st.dataframe(
                    original_df.head(10),
                    use_container_width=True,
                )

            with after_col:
                st.write("Cleaned Data")
                st.dataframe(
                    cleaned_df.head(10),
                    use_container_width=True,
                )

            st.subheader("5. Cleaning Results")

            result_col1, result_col2, result_col3 = st.columns(3)

            with result_col1:
                st.metric("Rows Before", len(original_df))

            with result_col2:
                st.metric("Rows After", len(cleaned_df))

            with result_col3:
                st.metric(
                    "New Quality Score",
                    f"{quality_score(cleaned_df)}%",
                )

            cleaning_log = make_cleaning_log(
                st.session_state.cleaning_logs
            )

            st.write("Cleaning Log")
            st.dataframe(cleaning_log, use_container_width=True)

            st.download_button(
                "Download Cleaned CSV",
                data=cleaned_df.to_csv(index=False).encode("utf-8"),
                file_name="cleaned_data.csv",
                mime="text/csv",
            )

            st.download_button(
                "Download Cleaning Log",
                data=cleaning_log.to_csv(index=False).encode("utf-8"),
                file_name="cleaning_log.csv",
                mime="text/csv",
            )

    except Exception as error:
        st.error(f"Could not read the CSV file: {error}")