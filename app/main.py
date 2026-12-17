import os
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .agent import AgentError, live, offline

app = FastAPI(title="AI Agent Workflows", version="1.0.0",
              description="Read-only fictional service desk. Offline by default.")

class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=500)

@app.get("/health")
def health():
    return {"ok": True, "mode": "offline" if not os.getenv("OPENAI_MODEL") else "live"}

@app.post("/v1/assist")
def assist(request: Question):
    model = os.getenv("OPENAI_MODEL")
    try:
        answer, trace = live(request.question, model) if model else offline(request.question)
    except AgentError as exc:
        raise HTTPException(status_code=502, detail="Agent could not complete the request") from exc
    return {"request_id": str(uuid4()), "mode": "live" if model else "offline",
            "answer": answer, "tool_trace": trace}
