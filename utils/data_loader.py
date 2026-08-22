import pandas as pd


def load_dataset(file_path):
    df = pd.read_csv(file_path)

    # Try converting columns containing "date" into datetime
    for column in df.columns:
        if "date" in column.lower():
            try:
                df[column] = pd.to_datetime(df[column])
            except Exception:
                pass

    return df