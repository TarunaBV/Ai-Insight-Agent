import pandas as pd


class DataLoader:

    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None

    def load_data(self):
        try:
            self.df = pd.read_csv(self.file_path)
            return self.df

        except FileNotFoundError:
            print(f"Error: Dataset not found at {self.file_path}")
            return None

        except Exception as e:
            print(f"Error while loading dataset: {e}")
            return None

    def get_dataset_info(self):
        if self.df is None:
            return None

        return {
            "columns": self.df.columns.tolist(),
            "rows": len(self.df),
            "data_types": self.df.dtypes.astype(str).to_dict()
        }