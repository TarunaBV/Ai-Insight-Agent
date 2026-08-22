import os
import json
import pandas as pd

from google import genai

from tools.pandas_tools import PandasTools


class InsightAgent:

    def __init__(self, df):

        self.df = df
        self.pandas_tools = PandasTools(df)

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        self.dataset_summary = (
            self.pandas_tools.get_dataset_summary()
        )

    def understand_question(self, question):

        prompt = f"""
You are an AI data analyst.

Convert the user's question into a JSON analysis plan.

Dataset information:
{json.dumps(self.dataset_summary, indent=2)}

User question:
{question}

Return ONLY valid JSON.

Use this format:

{{
    "filters": [
        {{
            "column": "column name",
            "operator": "equals or contains",
            "value": "value"
        }}
    ],
    "month": "month name or null",
    "group_by": "column name or null",
    "metric": "column name or null",
    "aggregation": "sum, mean, count, max or min",
    "sort_by": "column name or null",
    "order": "asc or desc",
    "limit": "number or null"
}}

Use exact column names from the dataset.
Do not calculate the answer.
Only create the analysis plan.
"""

        response = self.client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        text = response.text.strip()

        # Remove markdown JSON formatting if Gemini adds it
        text = text.replace("```json", "").replace("```", "").strip()

        return json.loads(text)

    def generate_answer(self, question, evidence):

        # Convert datetime safely for JSON
        evidence = evidence.copy()

        for column in evidence.columns:
            if pd.api.types.is_datetime64_any_dtype(evidence[column]):
                evidence[column] = evidence[column].astype(str)

        evidence_json = evidence.to_dict(orient="records")

        prompt = f"""
You are an AI business data analyst.

Answer the user's question using ONLY the calculated data evidence.

User question:
{question}

Calculated data evidence:
{json.dumps(evidence_json, indent=2, default=str)}

Rules:
1. Do not invent numbers.
2. Use only the evidence provided.
3. Give a clear and concise business answer.
4. If the evidence is empty, clearly say that no matching data was found.
"""

        response = self.client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        return response.text

    def ask(self, question):

        # Step 1: Understand intent
        plan = self.understand_question(question)

        # Step 2: Pandas analyzes actual dataset
        evidence = self.pandas_tools.execute_analysis(plan)

        # Step 3: Gemini interprets calculated evidence
        answer = self.generate_answer(question, evidence)

        return answer, plan, evidence