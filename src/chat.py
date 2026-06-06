from typing import Dict, List, Optional
import uuid

from pydantic import BaseModel

from src.chat_history import ChatHistory
from src.build_prompt import build_prompt 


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
def init():
    history = HandMaidSchema(
            chat_id=str(uuid.uuid4()),
            convo=[],
            latest=None,
            status='initialized'
            )
    return history.model_dump()


class Repartee(BaseModel):
    chat_id: str
    id: int
    prompt: str
    resp: Optional[str] = None
    status: str


@chat.add_logger()
def log(prompt: str, history: dict):
    history['status'] = 'prompted'
    latest = Repartee(
            id = len(history['convo']),
            chat_id = history['chat_id'],
            prompt =  prompt,
            status = 'prompted',
            )
    history['latest'] = latest.model_dump()


@chat.add_formatter() 
def formatter(history: dict):
    return build_prompt(history)


@chat.add_recap()
def recap(resp: str, history: dict) -> None:
    latest = history['latest']
    latest['resp'] = resp
    history['convo'].append(latest)
    history['status'] = 'ok'
