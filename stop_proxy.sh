#!/bin/bash

# Configuration
PORT=8046

# Find PID using lsof
PID=$(lsof -t -i :$PORT)

if [ -z "$PID" ]; then
    echo "No process found running on port $PORT."
else
    echo "Stopping proxy on port $PORT (PID: $PID)..."
    kill $PID

    # Wait for process to exit
    sleep 1
    if lsof -t -i :$PORT > /dev/null; then
        echo "Process didn't exit, forcing kill..."
        kill -9 $PID
    fi

    echo "Proxy stopped successfully."
fi
