#!/bin/bash
echo "🛑 Stopping Wazuh AI services..."

# Stop tmux sessions
tmux kill-session -t wazuh-backend 2>/dev/null || true
tmux kill-session -t wazuh-frontend 2>/dev/null || true

# Stop background processes
if [ -f backend.pid ]; then
    kill $(cat backend.pid) 2>/dev/null || true
    rm -f backend.pid
fi

if [ -f frontend.pid ]; then
    kill $(cat frontend.pid) 2>/dev/null || true
    rm -f frontend.pid
fi

# Kill any remaining processes
pkill -f "main.py" 2>/dev/null || true
pkill -f "server.py" 2>/dev/null || true

echo "✅ All services stopped"
