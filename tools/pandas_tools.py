import pandas as pd


class PandasTools:

    def __init__(self, df):
        self.df = df.copy()

    def get_dataset_summary(self):
        return {
            "columns": self.df.columns.tolist(),
            "data_types": {
                col: str(dtype)
                for col, dtype in self.df.dtypes.items()
            },
            "total_rows": len(self.df)
        }

    def execute_analysis(self, plan):
        """
        Executes an analysis plan generated from the user's question.
        """

        df = self.df.copy()

        # -------------------------
        # FILTERS
        # -------------------------
        filters = plan.get("filters", [])

        for filter_item in filters:

            column = filter_item.get("column")
            operator = filter_item.get("operator")
            value = filter_item.get("value")

            if column not in df.columns:
                continue

            if operator == "equals":
                df = df[df[column].astype(str).str.lower() == str(value).lower()]

            elif operator == "contains":
                df = df[
                    df[column]
                    .astype(str)
                    .str.contains(str(value), case=False, na=False)
                ]

        # -------------------------
        # MONTH FILTER
        # -------------------------
        month = plan.get("month")

        if month:
            for column in df.columns:
                if pd.api.types.is_datetime64_any_dtype(df[column]):
                    month_number = pd.to_datetime(
                        f"1 {month} 2024"
                    ).month

                    df = df[df[column].dt.month == month_number]
                    break

        # -------------------------
        # GROUPING + AGGREGATION
        # -------------------------
        group_by = plan.get("group_by")
        metric = plan.get("metric")
        aggregation = plan.get("aggregation", "sum")

        if group_by and metric:

            if group_by in df.columns and metric in df.columns:

                if aggregation == "sum":
                    result = (
                        df.groupby(group_by)[metric]
                        .sum()
                        .reset_index()
                    )

                elif aggregation == "mean":
                    result = (
                        df.groupby(group_by)[metric]
                        .mean()
                        .reset_index()
                    )

                elif aggregation == "count":
                    result = (
                        df.groupby(group_by)[metric]
                        .count()
                        .reset_index()
                    )

                elif aggregation == "max":
                    result = (
                        df.groupby(group_by)[metric]
                        .max()
                        .reset_index()
                    )

                elif aggregation == "min":
                    result = (
                        df.groupby(group_by)[metric]
                        .min()
                        .reset_index()
                    )

                else:
                    result = df

            else:
                result = df

        else:
            result = df

        # -------------------------
        # SORTING
        # -------------------------
        sort_by = plan.get("sort_by")

        if sort_by and sort_by in result.columns:
            ascending = plan.get("order", "desc").lower() == "asc"

            result = result.sort_values(
                by=sort_by,
                ascending=ascending
            )

        # -------------------------
        # LIMIT
        # -------------------------
        limit = plan.get("limit")

        if limit:
            result = result.head(int(limit))

        return result