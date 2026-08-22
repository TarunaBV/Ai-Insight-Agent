from dotenv import load_dotenv

from utils.data_loader import load_dataset
from agent.insight_agent import InsightAgent


load_dotenv()


DATASET_PATH = "data/dataset.csv"


def main():

    print("=" * 65)
    print("                 INSIGHTAGENT")
    print("              AI DATA ANALYST")
    print("=" * 65)

    print("\nLoading dataset...")

    df = load_dataset(DATASET_PATH)

    print(f"Dataset loaded successfully! Rows: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")

    agent = InsightAgent(df)

    print("\n" + "-" * 65)
    print("Ask a question (type 'exit' to quit):")

    while True:

        question = input("\n> ")

        if question.lower() in ["exit", "quit"]:
            print("\nExiting InsightAgent. Goodbye!")
            break

        try:

            answer, plan, evidence = agent.ask(question)

            print("\n" + "-" * 65)
            print("ANSWER:")
            print(answer)
            print("-" * 65)

        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()