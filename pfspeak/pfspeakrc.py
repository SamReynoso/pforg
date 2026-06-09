#!/usr/bin/env python
#   Service configurations setup

import os
import sys
import tomllib

from pathlib import Path
from typing import Optional
from platformdirs import PlatformDirs
from pydantic import BaseModel


_version: str = "handmaid"
_org_name: str = "pforg"
_app_name: str = "pfspeak"
_repo_id: str = "hexgrad/Kokoro-82M"
_latency: float = 0.2
_lang: str = 'a'

_platform_dirs = PlatformDirs(appname=_app_name, appauthor=_org_name)
_data_root = Path(_platform_dirs.user_data_dir)
_cache_root = Path(_platform_dirs.user_cache_dir)
_config_dir = Path(_platform_dirs.user_config_dir)

_model: Optional[str] = os.environ.get("TTS_MDOEL", None)
_config_file = _config_dir / (_app_name + ".toml")
_messages_dir = _data_root / "messages"
_pipeline_config = _data_root / "pipeline_config.json"
_pipe_path = _cache_root / "daemon.pipe"


_toml_template = (
f"""#   pfspeak.toml

voice = "bf_lily"
speach_speed = 1.0
samplerate = 24_000
queue_size = 128
startup_messages = true
"""
)

class PfSpeakConfig(BaseModel):

    version: str = _version
    org_name: str = _org_name
    app_name: str = _app_name

    config_file: Path = _config_file
    data_root: Path = _data_root
    cache_root: Path = _cache_root

    model: Optional[str] = _model
    pipeline_config: Path = _pipeline_config
    pipe_path: Path = _pipe_path
    repo_id: str = _repo_id
    latency: float = _latency
    lang: str = _lang
    messages_dir: Path = _messages_dir

    voice: str
    speach_speed: float
    samplerate: int
    queue_size: int
    startup_messages: bool




for app_dir in (_data_root, _config_dir, _cache_root, _messages_dir):
    try:
        app_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        sys.stderr.write("Could not create application directory.")
        sys.exit(130)


try:
    if not _pipe_path.exists():
        os.mkfifo(_pipe_path)
except Exception as e:
    sys.stderr.write("Could not create pipe.")
    sys.exit(131)


try:
    if not _config_file.exists():
        _config_file.write_text(_toml_template)
except Exception as e:
    print(e)
    sys.stderr.write("Failed to create PfChat configurations file.")
    sys.exit(129)

try:

    with _config_file.open("rb") as f:
        _config_toml_data = tomllib.load(f)

except Exception as e:
    print(e)
    sys.stderr.write("Failed to load pfchat.toml configuration file.\n")
    sys.exit(128)


config = PfSpeakConfig(**_config_toml_data)

if __name__ == "__main__":
    print(
f"""Running PfSpeakRC directly
Current Configuration

Application
    version:            {config.version}
    org name:           {config.org_name}
    app name:           {config.app_name}

Directories
    config file:        {config.config_file}
    data root:          {config.data_root}
    cache root:         {config.cache_root}
    messages dir:       {config.messages_dir}

Pipeline
    repo id:            {config.repo_id}
    model:              {config.model}
    pipeline config:    {config.pipeline_config}
    language:           {config.lang}

Audio
    voice:              {config.voice}
    speech speed:       {config.speach_speed}
    sample rate:        {config.samplerate}
    latency:            {config.latency}

Runtime
    queue size:         {config.queue_size}
    startup messages:   {config.startup_messages}
    pipe path:          {config.pipe_path}
"""
    )
