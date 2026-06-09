# PfSpeak

PfSpeak is a simple text-to-speech daemon built around Kokoro and SoundDevice. It is intended to serve as the voice 
subsystem for PfChat, but is currently developed as a standalone component.

## Project Status

PfSpeak is under active development.

This commit exists primarily as a historical milestone and is not considered a stable release. I maintain a linear, 
commit history and try to make at least one meaningful commit per day. This README documents the state of the project 
at the time of this commit.

## Development Notes

Several modules can be run directly for testing and development purposes.

### pfspeakrc.py

Loads and validates the PfSpeak configuration.

Running this module directly will display the currently loaded configuration and can be used to verify that 
configuration directories and files are being created correctly.

### imports.py

Performs dependency verification and initializes the Kokoro pipeline.

When run directly, this script acts as an import and environment check. It verifies that required packages can be 
imported and that the speech synthesis environment can be initialized successfully.

The ```bash --silent``` command line option suppresses spoken status messages and is intended for automated checks 
such as service startup verification.

### message_bootstrap.py

Generates and previews cached system messages used by the daemon.

This script can be used to regenerate the bundled status messages after modifying their text.

The ```bash --silent``` command line option disables audio playback during generation.
Current Installation Status

The installation script is still under development and should not be considered complete.

At the time of this commit, manual setup is still expected.

In particular:

+ Python dependencies must be installed manually.

+ Dependency conflicts may need to be resolved manually.

+ The generated system messages may need to be bootstrapped manually.

+ The service file generation process is still evolving.

### pipeline_config.json

PfSpeak currently expects a pipeline_config.json file to be available when initializing the Kokoro model.

Internally, Kokoro is capable of downloading this configuration through Hugging Face when it is missing. During 
development I chose to save a local copy and pass it directly to KModel during initialization.

At the time of this commit:

+ pipeline_config.json is not included in the repository.

+ No automatic fallback currently exists if the file is missing.

+ Startup will fail if the file cannot be located.

This behavior is temporary and will likely change as the installation process matures.
