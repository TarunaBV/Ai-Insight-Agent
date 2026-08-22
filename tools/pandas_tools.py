import pandas as pd


class PandasTools:

    def __init__(self, df):
        self.df = df.copy()

    def execute_analysis(self, plan):

        df = self.df.copy()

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
        # ANALYSIS SETTINGS
        # ---------------------------------
        group_by = plan.get("group_by")
        metric = plan.get("metric")
        aggregation = plan.get("aggregation")

        # Prevent list/dict values from breaking Pandas
        if isinstance(group_by, list):
            group_by = group_by[0] if group_by else None

        if isinstance(metric, list):
            metric = metric[0] if metric else None

        if isinstance(aggregation, list):
            aggregation = aggregation[0] if aggregation else None

        # ---------------------------------
        # SPECIAL DATE GROUPING
        # Supports:
        # month, year, date
        # ---------------------------------
        temporary_group_column = None

        if group_by in ["month", "month_name"]:

            date_columns = df.select_dtypes(
                include=["datetime", "datetimetz"]
            ).columns.tolist()

            if date_columns:
                date_column = date_columns[0]

                temporary_group_column = "__month__"

                df[temporary_group_column] = (
                    df[date_column]
                    .dt.strftime("%B")
                )

                group_by = temporary_group_column

        elif group_by == "year":

            date_columns = df.select_dtypes(
                include=["datetime", "datetimetz"]
            ).columns.tolist()

            if date_columns:
                date_column = date_columns[0]

                temporary_group_column = "__year__"

                df[temporary_group_column] = (
                    df[date_column].dt.year
                )

                group_by = temporary_group_column

        # ---------------------------------
        # GROUPING AND AGGREGATION
        # ---------------------------------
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
            isinstance(group_by, str)
            and isinstance(metric, str)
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
            isinstance(metric, str)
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
        # RENAME TEMPORARY DATE COLUMN
        # ---------------------------------
        if (
            temporary_group_column
            and temporary_group_column in result.columns
        ):
            result = result.rename(
                columns={
                    temporary_group_column: "month"
                }
            )

        # ---------------------------------
        # SORTING
        # ---------------------------------
        sort_by = plan.get("sort_by")
        order = plan.get("order", "desc")

        # Prevent list/dict errors
        if isinstance(sort_by, list):
            sort_by = sort_by[0] if sort_by else None

        if isinstance(order, list):
            order = order[0] if order else "desc"

        if (
            isinstance(sort_by, str)
            and sort_by in result.columns
        ):

            ascending = str(order).lower() == "asc"

            result = result.sort_values(
                by=sort_by,
                ascending=ascending
            )

        # ---------------------------------
        # LIMIT
        # ---------------------------------
        limit = plan.get("limit")

        if isinstance(limit, list):
            limit = limit[0] if limit else None

        if limit is not None:

            try:
                limit = int(limit)

                if limit > 0:
                    result = result.head(limit)

            except (ValueError, TypeError):
                pass

        return result