#!/usr/bin/env python
#   Service configurations setup

import sys
import tomllib

from pathlib import Path
from platformdirs import PlatformDirs
from pydantic import BaseModel


_version: str = "handmaid"
_org_name: str = "pforg"
_app_name: str = "pfchat"
_web_root: str = "www"
_web_mount: str = "/"

_default_model: str = "qwen2.5-coder"
_provider_request_path: str = "http://127.0.0.1:11434/api/generate"
_tts_enabled: bool = True

_platform_dirs = PlatformDirs(appname=_app_name, appauthor=_org_name)
_data_root = Path(_platform_dirs.user_data_dir)
_cache_root = Path(_platform_dirs.user_cache_dir)
_config_dir = Path(_platform_dirs.user_config_dir)
_tts_daemon_path: Path = _cache_root.parent / 'pfspeak' / 'daemon.pipe'
_config_file = _config_dir / (_app_name + ".toml")


_toml_template = (
f"""#   pfchat.toml

default_model = "{_default_model}"
provider_request_path = "{_provider_request_path}"
tts_daemon_path = "{_tts_daemon_path}"
tts_enabled = {'true' if _tts_enabled is True else 'false'}
"""
)


for app_dir in (_data_root, _config_dir, _cache_root):
    try:
        app_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(e)
        sys.stderr.write("Could not create application directory.")
        sys.exit(130)

try:
    if not _config_file.exists():
        _config_file.write_text(_toml_template)
except Exception as e:
    print(e)
    sys.stderr.write("Failed to create PfChat configurations file.")
    sys.exit(129)


class PfChatConfig(BaseModel):

    version: str = _version
    org_name: str = _org_name
    app_name: str = _app_name
    web_root: str = _web_root
    web_mount: str = _web_mount

    config_file: Path = _config_file
    data_root: Path = _data_root
    cache_root: Path = _cache_root

    default_model: str
    provider_request_path: str
    tts_daemon_path: str
    tts_enabled: bool


try:

    with _config_file.open("rb") as f:
        toml = tomllib.load(f)
        config = PfChatConfig(
                **toml
                )

except Exception as e:
    print(e)
    sys.stderr.write("Failed to load pfchat.toml configuration file.\n")
    sys.exit(128)


if __name__ == "__main__":
    print(
f'''Running PfChatRC directly:
Current Configurations.
    version:    {config.version}
    org name:   {config.org_name}
    app name:   {config.app_name}
    web:        {config.web_root}
    web mount:  {config.web_mount}

    config:     {config.config_file}
    data:       {config.data_root}
    cache:      {config.cache_root}

    model:          {config.default_model}
    provider:       {config.provider_request_path}
    tts daemon:     {config.tts_daemon_path}
    tts enabled:    {config.tts_enabled}
'''
    )
