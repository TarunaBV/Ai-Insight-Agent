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

            # Detect likely date columns from their names
            if "date" in column_lower or "time" in column_lower:
                converted = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

                # Convert only if at least half the values are valid dates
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