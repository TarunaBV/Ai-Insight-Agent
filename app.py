import os

from dotenv import load_dotenv

from agent.insight_agent import InsightAgent
from utils.data_loader import DataLoader


load_dotenv()


DATASET_PATH = "data/food_delivery_orders_dataset.csv"
MODEL_NAME = "gemini-3.5-flash-lite"


def main():

    print("=" * 65)
    print("                 INSIGHTAGENT")
    print("              AI DATA ANALYST")
    print("=" * 65)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print(
            "\nError: GEMINI_API_KEY not found in .env file."
        )
        return

    try:

        print("\nLoading dataset...")

        loader = DataLoader(DATASET_PATH)

        df = loader.load_data()

        dataset_profile = loader.get_dataset_profile(df)

        print(
            f"Dataset loaded successfully! Rows: {len(df)}"
        )

        print(
            f"Columns: {df.columns.tolist()}"
        )

        agent = InsightAgent(
            api_key=api_key,
            model_name=MODEL_NAME,
            df=df,
            dataset_profile=dataset_profile
        )

    except Exception as error:

        print(f"\nError loading dataset: {error}")
        return

    while True:

        print("\n" + "-" * 65)

        question = input(
            "Ask a question (type 'exit' to quit):\n> "
        ).strip()

        if question.lower() in ["exit", "quit"]:

            print(
                "\nExiting InsightAgent. Goodbye!"
            )

            break

        if not question:

            print(
                "\nPlease enter a question."
            )

            continue

        try:

            answer = agent.ask(question)

            print("\n" + "-" * 65)
            print("ANSWER:")
            print(answer)
            print("-" * 65)

        except Exception as error:

            print(
                f"\nError while analyzing the question: {error}"
            )


if __name__ == "__main__":
    main()