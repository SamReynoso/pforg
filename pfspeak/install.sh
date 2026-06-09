#!/usr/bin/env sh

# shellcheck source=/dev/null
# vim: set ft=bash ts=8 sts=8 sw=8 noet colorcolumn=120:

# New Bash Script
#	Description:
#		Put a description here



INSTALL_ROOT="$(pwd)"
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
PATH="$SCRIPT_DIR/../pfbin:$PATH"
export PATH


if [ -n "$PFLOG_LEVEL" ]
then
	pflogger very_verbose "Using log level from environment"
else
	PFLOG_LEVEL='VERY_VERBOSE'
	export PFLOG_LEVEL
	pflogger very_verbose "Could not get log level from environment falling back to 'very_verbose'"
fi


DATA_ROOT="$HOME/.local/share/pfspeak"
SERVICE_DIR="$HOME/.config/systemd/user"



pflogger green "PfSpeak Installer"


if ! command -v systemctl >/dev/null 2>&1
then
	pflogger error "systemctl was not found"
	pflogger yellow "User services require systemd"
	exit 128
fi


pflogger info "Install root: $INSTALL_ROOT"
pflogger info "Data root: $DATA_ROOT"
pflogger info "Service directory: $SERVICE_DIR"


if command -v python3 >/dev/null 2>&1
then
	pflogger success "Found python3"
else
	pflogger error "python3 was not found in PATH"
	exit 129
fi


pflogger info "Creating application directories"
if ! mkdir -p "$DATA_ROOT"
then
	pflogger error "Failed to create data directory '$DATA_ROOT'"
	exit 130
fi


if mkdir -p "$SERVICE_DIR"
then
	pflogger success "Application directories created"
else
	pflogger error "Failed to create service directory '$SERVICE_DIR'"
	exit 131
fi


pflogger info "Creating virtual environment"
if python3 -m venv "$DATA_ROOT/venv"
then
	pflogger success "Virtual environment created"
else
	pflogger error "Failed to create virtual environment"
	exit 132
fi


pflogger info "Activating virtual environment"
if . "$DATA_ROOT/venv/bin/activate"
then
	pflogger success "Virtual environment activated"
else
	pflogger error "Failed to activate virtual environment"
	exit 133
fi


pflogger info "Installing Python dependencies"
if pip install -r requirements.txt
then
	pflogger success "Python dependencies installed"
else
	pflogger error "Failed to install Python dependencies"
	exit 134
fi


PYTHON_BIN="$DATA_ROOT/venv/bin/python"
pflogger info "Using Python interpreter '$PYTHON_BIN'"
pflogger info "Running dependency verification"
if "$PYTHON_BIN" imports.py --silent 2>/dev/null
then
	pflogger success "Dependency verification passed"
else
	pflogger error "Dependency verification failed"
	exit 135
fi


pflogger info "Generating user service"
if cat > "$SERVICE_DIR/pfspeak.service" <<EOF
[Unit]
Description=PfSpeak TTS Daemon

[Service]
Type=simple
WorkingDirectory=$INSTALL_ROOT
ExecStartPre=$PYTHON_BIN imports.py --silent
ExecStart=$PYTHON_BIN $INSTALL_ROOT/pfspeak.py
Restart=on-failure

[Install]
WantedBy=default.target
EOF
then
	pflogger success "Service file created"
else
	pflogger error "Failed to write service file"
	exit 127
fi


pflogger info "Reloading systemd user configuration"
if systemctl --user daemon-reload
then
	pflogger success "Systemd configuration reloaded"
else
	pflogger error "Failed to reload systemd user configuration"
	exit 128
fi


pflogger info "Enabling pfspeak.service"
if systemctl --user enable pfspeak.service
then
	pflogger success "pfspeak.service enabled"
else
	pflogger error "Failed to enable pfspeak.service"
	pflogger yellow "You may need to inspect the service file manually"
	exit 129
fi


pflogger info "Starting pfspeak.service"
if ! systemctl --user start pfspeak.service
then
	pflogger error "Failed to start pfspeak.service"
	pflogger yellow "Check logs with:"
	pflogger yellow "systemctl --user status pfspeak.service"
	pflogger yellow "journalctl --user -u pfspeak.service"
	exit 130
fi

pflogger success "pfspeak.service started"
pflogger green "Installation complete"

pflogger info "Useful commands:"
pflogger yellow "systemctl --user status pfspeak.service"
pflogger yellow "systemctl --user restart pfspeak.service"
pflogger yellow "journalctl --user -u pfspeak.service -f"

exit 0
