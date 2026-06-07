import requests

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.chat import chat

from typing import Optional
from pydantic import BaseModel


WEB_ROOT = "www"
WEB_MOUNT = "/"
DEFAULT_MODEL = "qwen2.5-coder"
PROVIDER_REQUEST_PATH = "http://localhost:11434/api/generate"


app = FastAPI()


class HealthCheckRequest(BaseModel):
    client_name: str
    version: str


class HealthCheckResponse(BaseModel):
    status: str
    message: str


@app.post("/api/health", response_model=HealthCheckResponse)
async def health_check(request: HealthCheckRequest) -> HealthCheckResponse:
    return HealthCheckResponse(
            status="healthy",
            message=f"Hello {request.client_name} ({request.version})",
            )


class ChatRequest(BaseModel):
    chat_id: Optional[str]
    query: str


class ChatResponse(BaseModel):
    id: Optional[int]
    chat_id: Optional[str]
    status: str
    message: str


@chat.wrap_provider()
def ask_ollama(prompt, model=DEFAULT_MODEL):
    response = requests.post(
        PROVIDER_REQUEST_PATH,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
        },
        timeout=300,
    )

    response.raise_for_status()
    return response.json()["response"]


@app.post("/api/chat", response_model=ChatResponse)
async def chat_(request: ChatRequest) -> ChatResponse:

    def chat_continued(req: ChatRequest) -> ChatResponse:
        assert req.chat_id

        chat.load(req.chat_id)

        ask_ollama(req.query)

        latest = chat.latest

        if latest:
            message_id = latest['id']
            status = "ok"
            message = latest['resp']
        else:
            message_id = None
            message = "Chat failed to respond"
            status = "failed-to-respond"

        return ChatResponse(
                id=message_id,
                chat_id=req.chat_id,
                status=status,
                message=message,
                )

    def chat_start(req: ChatRequest) -> ChatResponse:
        ask_ollama(req.query)
        latest = chat.latest

        if latest:
            message_id = latest['id']
            chat_id=latest['chat_id']
            message = latest['resp']
            status = "ok"
        else:
            chat_id = None
            message_id = -1
            message = "Failed to start new chat."
            status = "failed-to-create"

        return ChatResponse(
                id=message_id,
                chat_id=chat_id,
                status=status,
                message=message,
                )

    if request.chat_id is None:
        resp = chat_start(request)
    else:
        resp = chat_continued(request)

    return resp


app.mount('', StaticFiles(directory='www', html=True), name='web')
