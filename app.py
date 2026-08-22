from agent.data_loader import DataLoader


DATASET_PATH = "data/dataset.csv"


def main():

    print("=" * 65)
    print("                 INSIGHTAGENT")
    print("              AI DATA ANALYST")
    print("=" * 65)

    print("\nLoading dataset...")

    loader = DataLoader(DATASET_PATH)

    df = loader.load_data()

    if df is None:
        return

    info = loader.get_dataset_info()

    print("\nDataset loaded successfully!")

    print(f"\nTotal Rows: {info['rows']}")
    print(f"Columns: {info['columns']}")

    print("\nData Types:")
    for column, dtype in info["data_types"].items():
        print(f"{column}: {dtype}")


if __name__ == "__main__":
    main()