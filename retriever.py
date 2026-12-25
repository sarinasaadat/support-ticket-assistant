import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "tickets.json"

SIMILARITY_THRESHOLD = 0.4


def load_documents():
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        tickets = json.load(file)

    documents = []

    for ticket in tickets:
        document = {
            "text": ticket["issue"],
            "metadata": {
                "id": ticket["id"],
                "resolution": ticket["resolution"]
            }
        }

        documents.append(document)

    return documents


def create_embeddings(model, documents):
    texts = []

    for document in documents:
        texts.append(document["text"])

    embeddings = model.encode(texts)

    return embeddings


def retrieve_ticket(query, model, documents, embeddings):
    query_embedding = model.encode(query)

    scores = model.similarity(query_embedding, embeddings)[0]

    best_index = scores.argmax().item()
    best_score = scores[best_index].item()

    if best_score < SIMILARITY_THRESHOLD:
        return None, best_score

    return documents[best_index], best_score