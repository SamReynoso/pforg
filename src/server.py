import os
import sys
import uuid
import requests

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.chat import chat

from typing import Optional
from pydantic import UUID4, BaseModel


WEB_ROOT = "www"
WEB_MOUNT = "/"
DEFAULT_MODEL = "qwen2.5-coder"
TTS_DAEMON_PATH = "/tmp/pfpipes/tts-daemon"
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
    chat_id: Optional[UUID4]
    query: str


class ChatResponse(BaseModel):
    id: int
    chat_id: UUID4
    status: str
    message: str


def try_to_speak_nonblocking(text: str):
    pipe_fd = os.open( TTS_DAEMON_PATH, os.O_WRONLY | os.O_NONBLOCK)
    try:
        os.write(pipe_fd, text.encode())
        ret = 0
    except BlockingIOError:
        sys.stderr.write("Pipe is currently unavailable.")
        ret = 1
    os.close(pipe_fd)
    return ret


@chat.wrap_provider()
def ask_ollama(prompt, model=DEFAULT_MODEL, **_):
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

    text_response = response.json()["response"]

    # TODO: Move this.
    try_to_speak_nonblocking(text_response)

    return text_response


def load_chat(instance, chat_id: UUID4):
    # Does nothing at the moment.
    history = {
            'version': 'handmaid',
            'chat_id': chat_id,
            'convo': [],
            'latest': None,
            'status': 'ongoing', 
        }
    instance.load(history)



@app.post("/api/chat", response_model=ChatResponse)
async def chat_(request: ChatRequest) -> ChatResponse:

    def chat_continued(req: ChatRequest) -> ChatResponse:
        assert req.chat_id

        load_chat(chat, req.chat_id)
        ask_ollama(req.query, chat_id=req.chat_id)
        latest = chat.latest

        if latest:
            message_id = latest['id']
            status = "ok"
            message = latest['resp']
        else:
            message_id = -1
            message = "Chat failed to respond"
            status = "faild-to-respond"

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
            message = latest['resp']
            status = "ok"
        else:
            message_id = -1
            message = "Faild to start new chat."
            status = "faild-to-create"

        chat_id = uuid.uuid4()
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
