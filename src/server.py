#
#
#


import uuid

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import UUID4, BaseModel
import requests

from typing import Optional, Union


WEB_ROOT="www"
WEB_MOUNT="/"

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


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:

    def get_message_id(chat_id: UUID4) -> int | None:
        if str(chat_id)[0] == "z":
            return None
        return 1

    def get_reply(query: str, chat_id: UUID4) -> Union[str, None]:
        if str(chat_id)[0] == query[0].lower():
            return None
        return 'hello'


    def chat_continued(req: ChatRequest) -> ChatResponse:
        assert req.chat_id
        message_id = get_message_id(req.chat_id)
        if message_id:
            message = get_reply(req.query, req.chat_id)
            if message:
                status="ok"
            else:
                message = "Chat failed to respond"
                status = "faild-to-respond"
        else:
            message_id = -1
            status = "id-not-found"
            message = "Faild to get chat."
        return ChatResponse(
                id=message_id,
                chat_id=req.chat_id,
                status=status,
                message=message,
                )

    def get_new_response(query: str) -> str | None:
        prompt = f'''
        {query}

        '''
        response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen3-coder",
                    "prompt": prompt,
                    "stream": False,
                    },
                timeout=300,
                )

        response.raise_for_status()

        data = response.json()
        resp = data.get("response", None)
        if resp:
            with open("/tmp/pfpipes/tts-daemon", "w") as pipe:
                pipe.write(resp)
        return resp

    def start_new_chat(req: str) -> tuple[str, UUID4] | tuple[None, UUID4]:
        chat_id = uuid.uuid4()
        message = get_new_response(req)
        if message:
            return message, chat_id
        return None, chat_id

    def chat_start(req: ChatRequest) -> ChatResponse:
        message_id = 1
        message, chat_id = start_new_chat(req.query)
        if message:
            status = "ok"
        else:
            status = "faild-to-create"
            message = "Faild to start new chat"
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
