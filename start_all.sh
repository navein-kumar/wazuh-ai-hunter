#!/bin/bash

echo "🚀 Starting Wazuh AI Threat Hunter..."

# Check if tmux is available, if not use background processes
if command -v tmux &> /dev/null; then
    # Kill existing sessions
    tmux kill-session -t wazuh-backend 2>/dev/null || true
    tmux kill-session -t wazuh-frontend 2>/dev/null || true
    
    # Start backend in tmux
    echo "🔧 Starting backend API..."
    tmux new-session -d -s wazuh-backend 'python3 main.py --log-path /root/nginxproxy/wazuh_docker/single-node/wazuh_logs --days 7 --port 8001 --model gpt-oss:120b-cloud'
    
    sleep 5
    
    # Start frontend in tmux
    echo "🌐 Starting frontend server..."
    tmux new-session -d -s wazuh-frontend 'python3 server.py'
    
    echo "📋 View logs: tmux attach -t wazuh-backend (or wazuh-frontend)"
else
    # Fallback to background processes
    echo "🔧 Starting backend API..."
    nohup python3 main.py --log-path /root/nginxproxy/wazuh_docker/single-node/wazuh_logs --days 7 --port 8001 --model gpt-oss:120b-cloud > backend.log 2>&1 &
    echo $! > backend.pid
    
    sleep 5
    
    echo "🌐 Starting frontend server..."
    nohup python3 server.py > frontend.log 2>&1 &
    echo $! > frontend.pid
    
    echo "📋 View logs: tail -f backend.log (or frontend.log)"
fi

echo ""
echo "✅ Services starting!"
echo "🌐 Frontend: http://localhost:8000"
echo "🔧 Backend:  http://localhost:8001"
echo "🔐 Login: admin / wazuh123"
echo "⏳ Wait 30-60 seconds for full startup"
