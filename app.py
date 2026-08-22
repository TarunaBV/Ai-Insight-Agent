import json
import os
import re

import pandas as pd
from dotenv import load_dotenv
from google import genai


load_dotenv()

MODEL = "gemini-3.5-flash"
DATASET_PATH = "data/dataset.csv"

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def load_dataset(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError("Dataset is empty.")

    return df


def prepare_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Detect and convert date columns
    date_candidates = [
        column
        for column in df.columns
        if "date" in column.lower()
        or "time" in column.lower()
    ]

    for date_column in date_candidates:
        df[date_column] = pd.to_datetime(
            df[date_column],
            errors="coerce"
        )

    return df


def get_relevant_columns(df: pd.DataFrame, question: str) -> list:
    """
    Select columns relevant to the user's question.
    Keeps key numeric/business columns for WHY questions.
    """

    question_lower = question.lower()
    selected = []

    # Match column names appearing in the question
    for column in df.columns:
        if column.lower() in question_lower:
            selected.append(column)

    # Keyword-to-column matching
    keyword_map = {
        "revenue": ["revenue"],
        "sales": ["revenue", "units_sold"],
        "units": ["units_sold"],
        "customers": ["customers"],
        "returns": ["returns"],
        "product": ["product"],
        "category": ["category"],
        "region": ["region"],
        "date": ["date"]
    }

    for keyword, columns in keyword_map.items():
        if keyword in question_lower:
            for column in columns:
                if column in df.columns and column not in selected:
                    selected.append(column)

    # WHY questions need broader evidence
    if "why" in question_lower:
        important_columns = [
            "date",
            "region",
            "product",
            "category",
            "units_sold",
            "revenue",
            "customers",
            "returns"
        ]

        for column in important_columns:
            if column in df.columns and column not in selected:
                selected.append(column)

    # Always keep date if the question contains time/month words
    time_words = [
        "january", "february", "march", "april",
        "may", "june", "july", "august",
        "september", "october", "november", "december",
        "date", "month", "daily", "trend"
    ]

    if any(word in question_lower for word in time_words):
        for column in df.columns:
            if "date" in column.lower() and column not in selected:
                selected.append(column)

    # Fallback
    if not selected:
        selected = df.columns.tolist()

    return selected


def extract_relevant_subset(
    df: pd.DataFrame,
    question: str
) -> pd.DataFrame:
    """
    Pandas extracts the relevant subset before
    sending evidence to the LLM.
    """

    subset = df.copy()
    question_lower = question.lower()

    # -----------------------------------------
    # MONTH FILTER
    # -----------------------------------------
    months = {
        "january": 1,
        "february": 2,
        "march": 3,
        "april": 4,
        "may": 5,
        "june": 6,
        "july": 7,
        "august": 8,
        "september": 9,
        "october": 10,
        "november": 11,
        "december": 12
    }

    requested_month = None

    for month_name, month_number in months.items():
        if month_name in question_lower:
            requested_month = month_number
            break

    if requested_month:
        for column in subset.columns:
            if pd.api.types.is_datetime64_any_dtype(subset[column]):
                subset = subset[
                    subset[column].dt.month == requested_month
                ]
                break

    # -----------------------------------------
    # VALUE FILTERS
    # Do not remove comparison data for WHY
    # questions such as:
    # "Why did South generate the highest revenue?"
    # -----------------------------------------
    if "why" not in question_lower:

        for column in subset.columns:

            if (
                subset[column].dtype == "object"
                or pd.api.types.is_string_dtype(subset[column])
            ):
                unique_values = (
                    subset[column]
                    .dropna()
                    .astype(str)
                    .unique()
                )

                for value in unique_values:
                    value_lower = value.lower()

                    if (
                        len(value_lower) > 1
                        and re.search(
                            rf"\b{re.escape(value_lower)}\b",
                            question_lower
                        )
                    ):
                        subset = subset[
                            subset[column]
                            .astype(str)
                            .str.lower() == value_lower
                        ]

    # -----------------------------------------
    # SELECT RELEVANT COLUMNS
    # -----------------------------------------
    columns = get_relevant_columns(
        subset,
        question
    )

    return subset[columns]


def build_evidence(
    df: pd.DataFrame,
    question: str
) -> dict:

    # Pandas extracts only the relevant subset
    subset = extract_relevant_subset(
        df,
        question
    )

    records = subset.copy()

    # Convert dates to readable strings
    for column in records.columns:
        if pd.api.types.is_datetime64_any_dtype(
            records[column]
        ):
            records[column] = records[column].dt.strftime(
                "%Y-%m-%d"
            )

    return {
        "question": question,
        "dataset_shape": {
            "rows": len(records),
            "columns": len(records.columns)
        },
        "columns": records.columns.tolist(),
        "data": records.to_dict(
            orient="records"
        )
    }


def ask_gemini(
    question: str,
    evidence: dict
) -> str:

    prompt = f"""
You are InsightAgent, an AI Data Analyst.

Answer the user's question using ONLY the supplied dataset evidence.

USER QUESTION:
{question}

DATASET EVIDENCE:
{json.dumps(evidence, indent=2, default=str)}

IMPORTANT RULES:

1. Understand the user's question before answering.

2. Answer the exact question directly.

3. Use only the supplied dataset evidence.
Never invent facts, values, dates, or calculations.

4. Distinguish carefully between:
- OBSERVED FACTS: directly supported by the data
- INTERPRETATIONS: reasonable conclusions from the data
- CAUSATION: a claim that one factor caused another

5. DO NOT claim causation unless the dataset provides
sufficient evidence to establish it.

6. When answering WHY questions:
- First compare the target with the relevant alternatives when
  comparison data is available.
- Then identify the strongest OBSERVED contributors from the data.
- Support the explanation with relevant numbers.
- Do not claim an exact cause unless the evidence establishes it.

7. For WHY questions, do not invent causes such as marketing,
customer preference, product quality, or seasonality unless
such information exists in the supplied evidence.

8. If the evidence supports only association, use phrases such as:
- "was associated with"
- "coincided with"
- "was the largest observed contributor"
- "the data suggests"

9. When answering a COMPARE question:
- Use a clean Markdown comparison table.
- Include the relevant groups and values.
- After the table, provide a concise Key Insight.

10. When answering TOP or BOTTOM N questions:
- Calculate and return exactly N results when enough records exist.
- Aggregate values correctly when multiple rows belong to the
  same date, region, product, or category.

11. When answering TOTAL, AVERAGE, MAXIMUM, or MINIMUM questions,
perform the calculation using the supplied evidence.

12. When answering TREND questions:
- Analyze the data chronologically.
- Describe whether it is increasing, decreasing, fluctuating,
  or stable based only on the evidence.

13. Preserve all filters and conditions in the question.

14. If the user asks for a DATE, return the actual calendar date.

15. Do not expose JSON, Pandas, Python, internal data structures,
or implementation details.

16. Do not add unnecessary explanations or recommendations.
Match the response to what the business analyst asked.

17. Keep the response concise, clear, and useful.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text.strip()


def print_result(result: str) -> None:

    print("\n" + "=" * 65)
    print("                     INSIGHTAGENT")
    print("=" * 65)

    print("\n" + result)

    print("\n" + "=" * 65)


def main():

    print("=" * 65)
    print("                 INSIGHTAGENT")
    print("              AI DATA ANALYST")
    print("=" * 65)

    print("\nLoading dataset...")

    df = load_dataset(DATASET_PATH)
    df = prepare_dataset(df)

    print(
        f"Dataset loaded successfully! Rows: {len(df)}"
    )

    print(
        f"Columns: {df.columns.tolist()}"
    )

    while True:

        print("\n" + "-" * 65)

        question = input(
            "Ask a question (type 'exit' to quit):\n> "
        ).strip()

        if question.lower() in ["exit", "quit"]:
            print(
                "\nThank you for using InsightAgent! 👋"
            )
            break

        if not question:
            print("Please enter a question.")
            continue

        try:

            print("\nAnalyzing dataset...")

            # Pandas extracts relevant evidence
            evidence = build_evidence(
                df,
                question
            )

            # ONE Gemini API call
            result = ask_gemini(
                question,
                evidence
            )

            print_result(result)

        except Exception as error:

            print(
                f"\n⚠ Error while processing: {error}"
            )


if __name__ == "__main__":
    main()