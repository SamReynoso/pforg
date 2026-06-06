from src.register_base_class import BaseRegister

from typing import Callable, Union


type Decorator = Callable


class ChatHistory(BaseRegister):
    def __init__(self) -> None:
        self._history = None
        self._history_init = None
        self._logger = None
        self._formatter = None
        self._recap = None

    @property
    def latest(self) -> Union[dict, None]:
        if self._history is None:
            return None
        return self._history['latest']

    @property
    def history(self):
        if self._history is None:
            assert self._history_init
            self._history = self._history_init()
        return self._history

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
            def wrapper(prompt: str, **kwargs):
                self.logger(prompt, self.history)
                message = self.formatter(self.history)
                resp = func(message, **kwargs)
                self.recap(resp, self.history)
                return self.history
            return wrapper
        return decorator

    def load(self, history_data: dict):
        self._history = history_data
