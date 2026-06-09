import sys
import os
import os
import json

from pfspeakrc import config

SILENT = "--silent" in sys.argv
if SILENT:
    config.startup_messages = False

from utils import get_message_player


try:
    # SoundDevice Import
    import sounddevice as sd
    assert sd
except ImportError:
     sys.stderr.write('Faild to import sounddevice.\n')
     sys.exit(128)

# System message function creation
system_message = get_message_player(sd)
system_message('import_check_start', samplerate=config.samplerate, wait_after=True)
 

try:
    # Daemon Pipe
    fd = os.open(config.pipe_path, os.O_RDONLY | os.O_NONBLOCK)
except Exception as e:
    system_message("fd_not_found", wait_after=True)
    sys.stderr.write(f"Could not get file descriptor\n")
    sys.exit(133)

try:
    # PyTorch Import
    import torch as _torch
except ImportError as e:
    system_message('torch_import_error', wait_after=True)
    sys.exit(129)

try:
    # Kokoro Import
    from kokoro import KPipeline as _KPipeline
    from kokoro import KModel as _KModel
except ImportError as e:
    sys.stderr.write("Faild to import kokoro.\n")
    system_message("kokoro_import_error", wait_after=True)
    sys.exit(130)

try:
    # Kokoro Config File
    with open(config.pipeline_config, "r") as f:
        pipeline_config = json.load(f)
except FileNotFoundError as e:
    sys.stderr.write('Could not find the config file.\n')
    system_message("config_not_found", wait_after=True)
    sys.exit(131)

system_message("import_check_success", wait_after=True)

if __name__ == "__main__":
    sys.exit(0)


try:
    # Pipeline Initialisation
    _device_type = 'cpu'

    if _torch.cuda.is_available():
        _device_type = 'cuda'
        system_message("cuda_found", wait_after=True)
    else:
        sys.stderr.write('CUDA GPU not available: Falling back to CPU\n')
        system_message("cuda_not_found", wait_after=True)

    _kmodel = _KModel(repo_id=config.repo_id, config=pipeline_config, model=config.model)
    pipeline = _KPipeline(repo_id=_kmodel.repo_id,model=_kmodel, lang_code=config.lang, device=_device_type)

except RuntimeError:
    sys.stderr.write("Failed to initialize the pipeline. Exiting with status '1'\n")
    system_message("pipeline_faild", wait_after=True)
    sys.exit(132)


system_message("pipeline_initialized", wait_after=True)

