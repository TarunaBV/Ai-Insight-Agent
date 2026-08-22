import json
import re

import pandas as pd
from google import genai

from tools.pandas_tools import PandasTools


class InsightAgent:

    def __init__(
        self,
        api_key,
        model_name,
        df,
        dataset_profile
    ):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.pandas_tools = PandasTools(df)
        self.dataset_profile = dataset_profile

    def _clean_json_response(self, text):
        text = text.strip()

        # Remove Markdown code fences if the model adds them
        text = re.sub(
            r"^```(?:json)?\s*",
            "",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"\s*```$",
            "",
            text
        )

        return text.strip()

    def understand_question(self, question):

        prompt = f"""
You are the planning component of an AI Data Analyst.

Your job is to convert the user's question into ONE JSON analysis plan.

DATASET PROFILE:
{json.dumps(self.dataset_profile, indent=2, default=str)}

USER QUESTION:
{question}

Return ONLY valid JSON.

Use exactly this structure:

{{
    "question_type": "direct",
    "filters": [
        {{
            "column": null,
            "operator": null,
            "value": null
        }}
    ],
    "group_by": null,
    "metric": null,
    "aggregation": null,
    "sort_by": null,
    "order": "desc",
    "limit": null
}}

RULES:

1. Use ONLY column names that exist in the dataset profile.

2. question_type must be one of:
   "direct", "why", "compare", "trend".

3. filters must contain only filters clearly requested
   or necessary from the question.
   If there are no filters, return [].

4. Supported operators are:
   "equals"
   "contains"
   "greater_than"
   "less_than"
   "greater_than_or_equal"
   "less_than_or_equal"

5. Supported aggregations are:
   "sum"
   "mean"
   "count"
   "max"
   "min"

6. For questions like:
   "highest revenue by region"
   use grouping, sum, descending sort and limit 1.

7. For TOP N questions:
   use order "desc" and the requested limit.

8. For BOTTOM N questions:
   use order "asc" and the requested limit.

9. For comparison questions:
   group by the entity being compared.
   Do not apply a limit unless explicitly requested.

10. For WHY questions:
    create a plan that provides enough evidence for an
    evidence-based explanation.
    If the question asks why one group performed highest,
    compare that group against the relevant alternatives.
    Do not filter away the alternatives unless explicitly requested.

11. For trend questions:
    group by an available date/time column when appropriate,
    and sort chronologically.

12. For total/overall questions:
    use aggregation without group_by.

13. Never invent columns or values.

Return JSON only.
"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        cleaned_text = self._clean_json_response(
            response.text
        )

        return json.loads(cleaned_text)

    def generate_answer(
        self,
        question,
        evidence,
        question_type
    ):

        evidence = evidence.copy()

        # Convert dates for JSON serialization
        for column in evidence.columns:
            if pd.api.types.is_datetime64_any_dtype(
                evidence[column]
            ):
                evidence[column] = evidence[
                    column
                ].dt.strftime("%Y-%m-%d")

        evidence_data = evidence.to_dict(
            orient="records"
        )

        prompt = f"""
You are InsightAgent, an AI Data Analyst.

Answer the user's question using ONLY the calculated
dataset evidence provided below.

USER QUESTION:
{question}

QUESTION TYPE:
{question_type}

CALCULATED DATA EVIDENCE:
{json.dumps(evidence_data, indent=2, default=str)}

RULES:

1. Answer the exact business question directly.

2. Use ONLY the calculated evidence.

3. Never invent values, causes, facts, or explanations.

4. Never mention:
   JSON, Python, Pandas, LLM, prompts,
   analysis plans, or internal processing.

5. If the evidence is empty, clearly state that no matching
   data was found.

6. For DIRECT questions:
   provide a concise answer with important numbers.

7. For WHY questions:
   explain the observed patterns and contributors using numbers.
   Do not claim causation unless directly supported by the data.
   If the data does not establish an exact cause, say that
   the evidence shows contributing patterns rather than
   proving the exact cause.

8. For COMPARE questions:
   provide a clean Markdown table.
   Then provide a short "Key Insight".

9. For TREND questions:
   explain whether the values are increasing, decreasing,
   fluctuating, or stable based on chronological evidence.

10. Keep the answer concise and business-friendly.
"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        return response.text.strip()

    def ask(self, question):

        # API CALL 1:
        # Understand question and create generic plan
        plan = self.understand_question(question)

        # Pandas performs actual calculations
        evidence = self.pandas_tools.execute_analysis(plan)

        # API CALL 2:
        # Interpret only the calculated evidence
        answer = self.generate_answer(
            question,
            evidence,
            plan.get("question_type", "direct")
        )

        return answer