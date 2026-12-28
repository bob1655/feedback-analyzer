"""REST API: upload a CSV, analyse every row automatically, read the results."""
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile

import database
from analyzer import analyze


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    yield


app = FastAPI(title="AI Customer Feedback Analyzer", lifespan=lifespan)


@app.post("/analyze")
def analyze_csv(file: UploadFile):
    try:
        df = pd.read_csv(file.file, sep=None, engine="python", encoding="utf-8-sig")
    except Exception:
        raise HTTPException(400, "Could not read this CSV file")
    if "feedback" not in df.columns:
        raise HTTPException(400, "CSV needs a 'feedback' column")
    saved, failed = 0, []
    for text in df["feedback"].dropna().astype(str):
        try:
            database.save(text, analyze(text))
            saved += 1
        except Exception as error:
            failed.append({"feedback": text, "error": str(error)})
    return {"saved": saved, "failed": failed}


@app.get("/results")
def results():
    return database.fetch_all()
