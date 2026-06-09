from pfchat.abs import BaseRegister

from typing import Callable, Dict, Union


type Decorator = Callable


class ChatHistory(BaseRegister):
    def __init__(self) -> None:
        self._history_init = None
        self._logger = None
        self._formatter = None
        self._recap = None
        self._active = None

    def load(self, chat_id: str):
        self._active = chat_id

    @property
    def history(self) -> Union[Dict, None]:
        assert callable(self._history_init)
        return self._history_init(chat_id=self._active)

    @property
    def latest(self) -> Union[Dict, None]:
        assert isinstance(self.history, dict)
        return self.history['latest']

    @property
    def logger(self):
        assert callable(self._logger)
        return self._logger

    @property
    def formatter(self):
        assert callable(self._formatter)
        return self._formatter

    @property
    def recap(self):
        assert callable(self._recap)
        return self._recap

    def add_history_init(self) -> Decorator:
        return self.register_as(self, "_history_init")

    def add_logger(self) -> Decorator:
        return self.register_as(self, "_logger")

    def add_formatter(self) -> Decorator:
        return self.register_as(self, "_formatter")

    def add_recap(self) -> Decorator:
        return self.register_as(self, "_recap")

    def wrap_provider(self) -> Decorator:
        def decorator(func):
            def wrapper(prompt: str, *args, **kwargs):
                history = self.history
                self.logger(prompt, history)
                message = self.formatter(history)
                resp = func(message, *args, **kwargs)
                self.recap(resp, history)
                return resp
            return wrapper
        return decorator
