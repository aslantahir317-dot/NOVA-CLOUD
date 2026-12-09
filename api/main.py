import os, secrets
from typing import Any
import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="NOVA CLOUD", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET","POST"], allow_headers=["*"])
API_KEY = os.getenv("NOVA_API_KEY", "")
MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "").rstrip("/")
MODEL_API_KEY = os.getenv("MODEL_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gemma-3-1b")

class ChatRequest(BaseModel):
    model: str = "gemma-3-1b"
    messages: list[dict[str, Any]] = Field(min_length=1)
    temperature: float = 0.7
    max_tokens: int = 512
    stream: bool = False

def auth(value):
    if not API_KEY: raise HTTPException(503, "Server API key is not configured.")
    if not value or not secrets.compare_digest(value, "Bearer " + API_KEY):
        raise HTTPException(401, "Invalid API key.")

@app.get("/")
def root(): return {"name":"NOVA CLOUD","status":"ok","docs":"/docs"}

@app.get("/health")
def health(): return {"status":"ok","service":"NOVA CLOUD","model_configured":bool(MODEL_BASE_URL),"model":MODEL_NAME}

@app.get("/v1/models")
def models(authorization: str | None = Header(default=None)):
    auth(authorization)
    return {"object":"list","data":[{"id":MODEL_NAME,"object":"model","owned_by":"nova"}]}

@app.post("/v1/chat/completions")
async def chat(body: ChatRequest, authorization: str | None = Header(default=None)):
    auth(authorization)
    if body.stream: raise HTTPException(400, "Streaming is not enabled yet.")
    if not MODEL_BASE_URL:
        raise HTTPException(503, "Cloud model endpoint is not configured. Render free hosts the API, not Gemma inference.")
    url = MODEL_BASE_URL if MODEL_BASE_URL.endswith("/chat/completions") else MODEL_BASE_URL + "/chat/completions"
    headers = {"Content-Type":"application/json"}
    if MODEL_API_KEY: headers["Authorization"] = "Bearer " + MODEL_API_KEY
    payload = body.model_dump()
    payload["model"] = MODEL_NAME
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e: raise HTTPException(502, f"Model provider HTTP {e.response.status_code}")
    except httpx.RequestError: raise HTTPException(502, "Could not reach model provider.")
