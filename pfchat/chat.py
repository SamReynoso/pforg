import uuid

from pydantic import BaseModel

from pfchat.side_effects import (
        send_to_tts_service,
        read_history_from_file,
        write_history_to_file,
        )
from pfchat.history import ChatHistory
from pfchat.build_prompt import build_prompt 

from typing import Dict, List, Optional, Union


chat = ChatHistory()


class BaseSchema(BaseModel):
    version: str


class HandMaidSchema(BaseSchema):
    version: str = 'handmaid'
    chat_id: str
    convo: List
    latest: Optional[Dict]
    status: str


@chat.add_history_init()
def init(chat_id: Optional[str]) -> Union[Dict, None]:
    if chat_id:
        history = read_history_from_file(chat_id)
        if history is None:
            raise RuntimeError("Could not read chat history from filesystem.")
        return history
    else:
        chat_id = str(uuid.uuid4())

        history = HandMaidSchema(
                chat_id=chat_id,
                convo=[],
                latest=None,
                status='initialized'
                )

        chat.load(chat_id)

        return history.model_dump()


class Repartee(BaseModel):
    chat_id: str
    id: int
    prompt: str
    resp: Optional[str] = None
    status: str


@chat.add_logger()
def log(prompt: str, history: dict) -> None:
    if history['latest']:
        history['convo'].append(history['latest'])
    latest = Repartee(
            id=len(history['convo']) + 1,
            chat_id=history['chat_id'],
            prompt=prompt,
            resp=None,
            status='pending',
            )
    history['latest'] = latest.model_dump()
    history['status'] = 'pending'


@chat.add_formatter() 
def formatter(history: dict) -> str:
    return build_prompt(history)


@chat.add_recap()
def recap(resp: str, history: dict) -> None:
    latest = history['latest']
    latest['resp'] = resp
    history['status'] = 'ok'

    write_history_to_file(history)
    send_to_tts_service(latest['resp'])

