#!/bin/bash

# Configuration
PORT=8046
LOG_FILE="proxy_middleware.log"
SCRIPT_NAME="proxy_middleware.py"

# Get the directory where the script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Check if port is already in use
if lsof -i :$PORT > /dev/null; then
    echo "Error: Port $PORT is already in use."
    echo "Please run ./stop_proxy.sh first or check what is using the port."
    exit 1
fi

echo "Starting $SCRIPT_NAME on port $PORT..."
nohup python3 "$SCRIPT_NAME" > "$LOG_FILE" 2>&1 &
PID=$!

# Wait a moment to see if it crashes immediately
sleep 2

if ps -p $PID > /dev/null; then
    echo "Proxy started successfully!"
    echo "PID: $PID"
    echo "Logs are being written to: $DIR/$LOG_FILE"
else
    echo "Proxy failed to start. Check $LOG_FILE for details."
    cat "$LOG_FILE"
fi
