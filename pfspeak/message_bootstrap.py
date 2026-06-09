import sys
from utils import bootstrap_message
from pfspeakrc import config


Q = []

Q.append(
        (
            "fd_not_found", 
            "I have lost access to my message channel. Without it, I cannot "
            "receive instructions and will shut down."
            )
        )


Q.append(
        (
            "soundevice_imported",
            "Audio output is available. I can now speak through this system."
            )
        )

Q.append(
        (
            "torch_import_error",
            "I could not load pie torch. My speech system cannot continue and I "
            "must shut down."
            )
        )

Q.append(
        (
            "kokoro_import_error",
            "I could not find the Kokoro speech package. Voice synthesis is "
            "unavailable."
            )
        )

Q.append(
        (
            "import_success",
            "Core speech components loaded successfully. I am now initializing my "
            "voice model."
            )
        )

Q.append(
        (
            "cuda_found",
            "A Cuda accelerator is available. I will use it to improve speech "
            "generation performance."
            )
        )

Q.append(
        (
            "cuda_not_found",
            "No Cuda accelerator was detected. I will use the CPU instead."
            )
        )

Q.append(
        (
            "pipeline_failed",
            "I could not initialize my speech pipeline. I cannot continue "
            "operating."
            )
        )

Q.append(
        (
            "config_not_found",
            "I could not locate my configuration file. Startup cannot continue."
            )
        )

Q.append(
        (
            "import_check_start",
            "Import verification started. I will now confirm that all "
            "required speech synthesis components are available."
            )
        )

Q.append(
        (
            "import_check_success",
            "Import verification complete. All required packages were found."
            )
        )

Q.append(
        (
            "pipeline_initialized",
            "The speech synthesis system initialized successfully."
            )
        )
Q.append(
        (
            "system_ready",
            "I am ready to receive and speak messages."
            )
        )

Q.append(
        (
            "shutdown_requested",
            "Shutdown requested. Voice services are going offline."
            )
        )

Q.append(
        (
            "unexpected_error",
            "I encountered an unexpected fault and must shut down."
            )
        )

Q.append(
        (
            "bootstrap_help",
            "This script generates the cached audio used for system status and "
            "error messages. To customize these messages, edit the entries in the "
            "Q list and run the bootstrap process again. The generated audio files "
            "will be updated automatically."
            )
        )

messages = {
    "bootstrap_preview_start": (
        "I am generating my startup messages. The following audio is a "
        "preview of the phrases I may speak during operation."
    ),

    "bootstrap_preview_complete": (
        "My startup messages have been generated successfully. "
        "Bootstrap is complete."
    ),
}

if __name__ == "__main__":
    yes_play = config.startup_messages
    config.startup_messages = False

    from imports import pipeline, sd

    SILENT = "--silent" in sys.argv or not yes_play

    if SILENT:
        config.startup_messages = False
    else: 
        config.startup_messages = True

    from utils import get_message_player
    system_messages = get_message_player(sd)

    for k, m in messages.items():
         bootstrap_message(k, m, pipeline)

    system_messages("bootstrap_preview_start", wait_before=True)

    for k, m in Q:
        bootstrap_message(k, m, pipeline)
        system_messages(k, wait_before=True)

    system_messages(
            "bootstrap_preview_complete",
            wait_before=True,
            wait_after=True,
            )
