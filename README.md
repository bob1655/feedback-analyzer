# AI Customer Feedback Analyzer

Classifies customer feedback by sentiment, issue category and priority with a local LLM.

**Stack:** Python, FastAPI, PostgreSQL, Ollama (Llama 3.2 3B), Pandas, Streamlit

**Flow:** CSV upload -> FastAPI -> local LLM (JSON schema output) -> PostgreSQL -> Streamlit dashboard

## Run (Windows PowerShell)
Requires Python, PostgreSQL and Ollama.

    ollama pull llama3.2:3b
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env   # add your PostgreSQL password
    uvicorn api:app
    streamlit run dashboard.py    # in a second terminal

## Evaluation
The model (Llama 3.2 3B) was compared with AI-generated reference labels for 50 fictional messages.

| Field | Accuracy |
|---|---|
| Sentiment | 78% |
| Priority | 72% |
| Category | 58% |

Category is the weakest field and the main point for improvement.