# AI Support Ticket Assistant

A Retrieval-Augmented Generation (RAG) application that
retrieves relevant historical support tickets and generates
context-grounded solutions using Google Gemini.

## Features

- Semantic search over historical support tickets
- Sentence Transformer embeddings
- Cosine similarity-based retrieval
- Configurable similarity threshold
- Context-grounded answer generation
- Source ticket references
- Searchable knowledge base
- Streamlit user interface
- FastAPI REST API
- Retrieval evaluation
- Automated API testing with pytest

## Architecture

```mermaid
flowchart TD
    A[Streamlit UI] --> B[FastAPI Backend]
    B --> C[Retriever]
    C --> D[Sentence Transformer]
    D --> E[Cosine Similarity]
    E --> F{Relevant Ticket?}
    F -->|Yes| G[Gemini Generator]
    F -->|No| H[No Relevant Ticket Found]
    G --> I[Answer and Source Ticket]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Embedding Model | all-MiniLM-L6-v2 |
| Semantic Search | Sentence Transformers |
| Similarity Metric | Cosine Similarity |
| LLM | Google Gemini |
| Backend | FastAPI |
| Frontend | Streamlit |
| HTTP Client | Requests |
| Testing | pytest |
| Data Storage | JSON |

## Project Structure

```text
support-ticket-assistant/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── tickets.json
│   ├── evaluation.json
│   └── evaluation_holdout.json
├── tests/
│   └── test_api.py
├── api.py
├── app.py
├── main.py
├── retriever.py
├── generator.py
├── evaluate.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository.

2. Create a virtual environment.

```bash
python -m venv venv
```

3. Activate the virtual environment on Windows.

```bash
venv\Scripts\activate
```

4. Install dependencies.

```bash
pip install -r requirements.txt
```

5. Create a `.env` file using `.env.example` and add
your Gemini API key.

## Running the Application

Start the FastAPI backend:

```bash
uvicorn api:app --reload
```

Start the Streamlit frontend in a separate terminal:

```bash
streamlit run app.py
```

Frontend:

http://localhost:8501

API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API availability |
| GET | /tickets | Retrieve knowledge base records |
| POST | /ask | Search tickets and generate an answer |

### Example Request

```json
{
    "query": "My password reset link has expired."
}
```

### Example Response

Illustrative response:

```json
{
    "found": true,
    "answer": "Request a new password reset email.",
    "source": "TKT-001",
    "similarity_score": 0.81,
    "ticket": {
        "text": "The password reset link has expired.",
        "metadata": {
            "id": "TKT-001",
            "resolution": "Request a new password reset email."
        }
    }
}
```

## Retrieval Evaluation

The retrieval pipeline was evaluated using synthetic
support queries with predefined expected ticket IDs.

| Experiment | Threshold | Correct | Accuracy |
|---|---:|---:|---:|
| Initial baseline | 0.5 | 10/12 | 83.33% |
| Dataset optimization | 0.5 | 11/12 | 91.67% |
| Additional evaluation | 0.5 | 4/8 | 50.00% |
| Threshold tuning | 0.4 | 7/8 | 87.50% |

The experiments demonstrate the impact of document
quality and similarity threshold selection on
retrieval performance.

These results are based on small synthetic datasets.
The additional evaluation set was used for threshold
tuning and is therefore no longer an independent
holdout test set.

Run retrieval evaluation:

```bash
python evaluate.py
```

Run additional evaluation:

```bash
python evaluate.py evaluation_holdout.json
```

## Automated Testing

```bash
python -m pytest -v
```

API tests cover:

- Health endpoint
- Knowledge base retrieval
- Relevant queries
- Irrelevant queries
- Empty input validation
- LLM service failures
- Prevention of unnecessary LLM calls

External AI dependencies are mocked during API testing.

## Limitations

- Small synthetic knowledge base
- Single-ticket retrieval
- In-memory embedding storage
- No user authentication
- No independent evaluation of generated answer quality
- Intended for local development and demonstration

## Future Improvements

- Vector database integration
- Hybrid search
- Reranking
- Larger evaluation datasets
- Answer quality evaluation
- Authentication and access control
- Docker-based deployment

## Author

Sarina Saadat

