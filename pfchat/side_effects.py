import os
import sys
import json

from pfchatrc import config

from typing import Dict, Union


def read_history_from_file(chat_id) -> Union[Dict, None]:
    try:
        with open(config.data_root / chat_id, "r") as f:
            return json.load(f)
    except Exception as e:
        del e
        sys.stderr.write("Failed to get chat record matching it.")
        return None


def send_to_tts_service(text: str):
    print(f"sending text:({len(text)}) to the tts service.")

    def send(fd, text):
        print("sending...")
        os.write(fd, ("$BREAK\n" + text + "\n").encode())

    try:
        pipe_fd = os.open(config.tts_daemon_path, os.O_WRONLY | os.O_NONBLOCK)
    except OSError:
        print("Something went wrong while opening pipe to TTS daemon.")
        sys.stderr.write("Something went wrong while opening pipe to TTS daemon.")
        return 2

    try:
        send(pipe_fd, text)
        ret = 0
    except BlockingIOError:
        print("Pipe is currently unavailable.")
        sys.stderr.write("Pipe is currently unavailable.")
        ret = 1

    if ret == 0:
        print("send completed without any errors.")
    else:
        print("failed to send text to tts service.")
    os.close(pipe_fd)
    return ret


def write_history_to_file(history: dict):
    chat_id = history.get('chat_id', None)
    try:
        assert chat_id is not None
        config.data_root.mkdir(parents=True, exist_ok=True)
        (config.data_root / chat_id).write_text(json.dumps(history))
    except AssertionError:
        raise TypeError("History is missing value: chat_id")
    except Exception as e:
        sys.stderr.write("Unexpected error while attempting to write history file.")
        raise e

