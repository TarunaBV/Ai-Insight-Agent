import pandas as pd


class PandasTools:

    def __init__(self, df):
        self.df = df.copy()

    def execute_analysis(self, plan):

        df = self.df.copy()

        # ---------------------------------
        # VALIDATE PLAN
        # ---------------------------------
        if not isinstance(plan, dict):
            raise ValueError("Invalid analysis plan.")

        # ---------------------------------
        # FILTERS
        # ---------------------------------
        filters = plan.get("filters", [])

        if not isinstance(filters, list):
            filters = []

        for item in filters:

            if not isinstance(item, dict):
                continue

            column = item.get("column")
            operator = item.get("operator")
            value = item.get("value")

            if column not in df.columns:
                continue

            try:
                if operator == "equals":
                    df = df[
                        df[column].astype(str).str.lower()
                        == str(value).lower()
                    ]

                elif operator == "contains":
                    df = df[
                        df[column]
                        .astype(str)
                        .str.contains(
                            str(value),
                            case=False,
                            na=False
                        )
                    ]

                elif operator == "greater_than":
                    df = df[df[column] > value]

                elif operator == "less_than":
                    df = df[df[column] < value]

                elif operator == "greater_than_or_equal":
                    df = df[df[column] >= value]

                elif operator == "less_than_or_equal":
                    df = df[df[column] <= value]

            except Exception:
                continue

        # ---------------------------------
        # GROUPING AND AGGREGATION
        # ---------------------------------
        group_by = plan.get("group_by")
        metric = plan.get("metric")
        aggregation = plan.get("aggregation")

        result = df

        valid_aggregations = [
            "sum",
            "mean",
            "count",
            "max",
            "min"
        ]

        if aggregation not in valid_aggregations:
            aggregation = None

        # Grouped calculation
        if (
            group_by
            and metric
            and aggregation
            and group_by in df.columns
            and metric in df.columns
        ):

            grouped = df.groupby(
                group_by,
                dropna=False
            )[metric]

            if aggregation == "sum":
                result = grouped.sum().reset_index()

            elif aggregation == "mean":
                result = grouped.mean().reset_index()

            elif aggregation == "count":
                result = grouped.count().reset_index()

            elif aggregation == "max":
                result = grouped.max().reset_index()

            elif aggregation == "min":
                result = grouped.min().reset_index()

        # Overall calculation
        elif (
            metric
            and aggregation
            and metric in df.columns
        ):

            if aggregation == "sum":
                value = df[metric].sum()

            elif aggregation == "mean":
                value = df[metric].mean()

            elif aggregation == "count":
                value = df[metric].count()

            elif aggregation == "max":
                value = df[metric].max()

            elif aggregation == "min":
                value = df[metric].min()

            result = pd.DataFrame({
                metric: [value]
            })

        # ---------------------------------
        # SORTING
        # ---------------------------------
        sort_by = plan.get("sort_by")
        order = plan.get("order", "desc")

        if sort_by in result.columns:

            ascending = str(order).lower() == "asc"

            result = result.sort_values(
                by=sort_by,
                ascending=ascending
            )

        # ---------------------------------
        # LIMIT
        # ---------------------------------
        limit = plan.get("limit")

        if limit is not None:
            try:
                limit = int(limit)

                if limit > 0:
                    result = result.head(limit)

            except (ValueError, TypeError):
                pass

        return result