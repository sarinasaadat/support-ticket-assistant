import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

from retriever import (
    load_documents,
    create_embeddings,
    retrieve_ticket
)

from generator import create_client, generate_answer


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.model = SentenceTransformer("all-MiniLM-L6-v2")

    app.state.documents = load_documents()

    app.state.embeddings = create_embeddings(
        app.state.model,
        app.state.documents
    )

    yield


app = FastAPI(
    title="Support Ticket Assistant API",
    version="1.0.0",
    lifespan=lifespan
)


class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


@app.get("/health")
def health_check():

    return {"status": "healthy"}


@app.get("/tickets")
def get_tickets():

    return app.state.documents


@app.post("/ask")
def ask(request: QueryRequest):

    query = request.query.strip()

    if not query:

        raise HTTPException(
            status_code=422,
            detail="Query cannot be empty."
        )

    ticket, score = retrieve_ticket(
        query,
        app.state.model,
        app.state.documents,
        app.state.embeddings
    )

    if ticket is None:

        return {
            "found": False,
            "answer": "No relevant ticket found.",
            "source": None,
            "similarity_score": round(score, 4),
            "ticket": None
        }

    try:

        client = create_client()

        answer = generate_answer(
            client,
            query,
            ticket
        )

        if not answer:
            raise ValueError("Empty response from Gemini.")

    except Exception:

        logging.exception("Answer generation failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate an answer."
        )

    return {
        "found": True,
        "answer": answer,
        "source": ticket["metadata"]["id"],
        "similarity_score": round(score, 4),
        "ticket": ticket
    }