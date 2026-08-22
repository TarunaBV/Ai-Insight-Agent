import pandas as pd


class DataLoader:

    def __init__(self, file_path):
        self.file_path = file_path

    def load_data(self):
        df = pd.read_csv(self.file_path)

        if df.empty:
            raise ValueError("The dataset is empty.")

        df = self._convert_date_columns(df)

        return df

    def _convert_date_columns(self, df):
        df = df.copy()

        for column in df.columns:
            column_lower = column.lower()

            # Skip numeric columns completely.
            # Example:
            # actual_delivery_time_minutes
            # preparation_time_minutes
            # order_hour
            if pd.api.types.is_numeric_dtype(df[column]):
                continue

            # Only consider columns that are likely to store
            # actual date/time values.
            date_keywords = [
                "date",
                "timestamp",
                "datetime",
                "created_at",
                "updated_at"
            ]

            is_likely_date = any(
                keyword in column_lower
                for keyword in date_keywords
            )

            if not is_likely_date:
                continue

            converted = pd.to_datetime(
                df[column],
                errors="coerce"
            )

            # Convert only if most values are valid dates
            if converted.notna().mean() >= 0.5:
                df[column] = converted

        return df

    def get_dataset_profile(self, df):
        profile = {
            "columns": df.columns.tolist(),
            "data_types": {
                column: str(dtype)
                for column, dtype in df.dtypes.items()
            },
            "total_rows": len(df),
            "numeric_columns": df.select_dtypes(
                include="number"
            ).columns.tolist(),
            "date_columns": df.select_dtypes(
                include=["datetime", "datetimetz"]
            ).columns.tolist(),
            "sample_rows": df.head(3).astype(str).to_dict(
                orient="records"
            )
        }

        return profile