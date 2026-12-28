"""Send one feedback message to a local LLM and get structured output back."""
import os
from typing import Literal

import requests
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

SYSTEM = """You classify customer feedback about an app or web shop.
sentiment: positive, neutral or negative.
category: login, performance, delivery, payment, usability, other, or none (no problem mentioned).
priority: high (user is blocked or loses money), medium (annoying problem), low (no or minor problem).
summary: the problem in at most 8 words."""


class Analysis(BaseModel):
    sentiment: Literal["positive", "neutral", "negative"]
    category: Literal["login", "performance", "delivery", "payment", "usability", "other", "none"]
    priority: Literal["low", "medium", "high"]
    summary: str


def analyze(text: str) -> Analysis:
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": text},
            ],
            "format": Analysis.model_json_schema(),
            "options": {"temperature": 0},
            "stream": False,
        },
        timeout=180,
    )
    response.raise_for_status()
    return Analysis.model_validate_json(response.json()["message"]["content"])
