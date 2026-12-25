import json
from pathlib import Path
from sentence_transformers import SentenceTransformer
import sys

from retriever import (
    load_documents,
    create_embeddings,
    retrieve_ticket
)


BASE_DIR = Path(__file__).resolve().parent
filename = sys.argv[1] if len(sys.argv) > 1 else "evaluation.json"

EVALUATION_PATH = BASE_DIR / "data" / filename


def evaluate():

    model = SentenceTransformer("all-MiniLM-L6-v2")

    documents = load_documents()
    embeddings = create_embeddings(model, documents)

    with open(EVALUATION_PATH, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    correct = 0

    for case in test_cases:

        query = case["query"]
        expected = case["expected_ticket"]

        ticket, score = retrieve_ticket(
            query, model, documents, embeddings
        )

        actual = (
            ticket["metadata"]["id"]
            if ticket is not None
            else None
        )

        if actual == expected:
            correct += 1
            status = "PASS"
        else:
            status = "FAIL"

        print(f"Query: {query}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual}")
        print(f"Similarity: {score:.4f}")
        print(f"Result: {status}")
        print("-" * 50)

    accuracy = correct / len(test_cases)

    print(f"Total test cases: {len(test_cases)}")
    print(f"Correct results: {correct}")
    print(f"Accuracy: {accuracy:.2%}")


if __name__ == "__main__":
    evaluate()