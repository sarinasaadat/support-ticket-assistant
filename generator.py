import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")


def create_client():
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY is missing.")

    return genai.Client(api_key=API_KEY)


def generate_answer(client, query, ticket):
    issue = ticket["text"]
    resolution = ticket["metadata"]["resolution"]

    prompt = f"""
    You are a technical support assistant.

    Answer the user's question using only the provided ticket.
    Do not invent information.
    If the ticket does not contain enough information, say so.

    User question: {query}

    Retrieved ticket:
    Issue: {issue}
    Resolution: {resolution}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text