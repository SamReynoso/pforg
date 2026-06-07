import os
import sys
import json
from typing import Dict, Union


TTS_DAEMON_PATH = "/tmp/pfpipes/tts-daemon"


def read_history_from_file(chat_id) -> Union[Dict, None]:
    try:
        with open(f"data/{chat_id}", "r") as f:
            return json.load(f)
    except Exception as e:
        del e
        sys.stderr.write("Failed to get chat record matching it.")
        return None


def send_to_tts_service(text: str):

    def send(fd, text):
        os.write(fd, ("$BREAK\n" + text + "\n").encode())

    try:
        pipe_fd = os.open(TTS_DAEMON_PATH, os.O_WRONLY | os.O_NONBLOCK)
    except OSError:
        sys.stderr.write("Something went wrong while opening pipe to TTS daemon.")
        return 2

    try:
        send(pipe_fd, text)
        ret = 0
    except BlockingIOError:
        sys.stderr.write("Pipe is currently unavailable.")
        ret = 1

    os.close(pipe_fd)
    return ret


def write_history_to_file(history: dict):
    try:
        with open(f"data/{history["chat_id"]}", "w") as f:
            json.dump(history, f)
    except Exception as e:
        sys.stderr.write("oops")
        raise e

