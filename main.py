from sentence_transformers import SentenceTransformer
from retriever import load_documents, create_embeddings, retrieve_ticket
from generator import create_client, generate_answer


def main():
    model = SentenceTransformer("all-MiniLM-L6-v2")

    documents = load_documents()
    embeddings = create_embeddings(model, documents)

    query = input("Describe your issue: ").strip()

    if not query:
        print("Please describe your issue.")
        return

    ticket, score = retrieve_ticket(
        query, model, documents, embeddings
    )

    if ticket is None:
        print("No relevant ticket found.")
        return

    client = create_client()
    answer = generate_answer(client, query, ticket)

    print(f"Answer: {answer}")
    print(f"Source: {ticket['metadata']['id']}")
    print(f"Similarity score: {score:.4f}")


if __name__ == "__main__":
    main()