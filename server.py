#!/usr/bin/env python3
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets
import uvicorn

app = FastAPI()
security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if not (secrets.compare_digest(credentials.username, "admin") and 
            secrets.compare_digest(credentials.password, "wazuh123")):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return credentials.username

@app.get("/", response_class=HTMLResponse)
async def get_ui(username: str = Depends(authenticate)):
    return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Wazuh AI</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0d1117;
            color: #e6edf3;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .header {
            background: #161b22;
            border-bottom: 1px solid #30363d;
            padding: 16px 24px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .logo { font-size: 18px; font-weight: 600; }
        .status { color: #7c3aed; font-size: 14px; }
        
        .chat-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            max-width: 800px;
            margin: 0 auto;
            width: 100%;
            padding: 0 24px;
        }
        
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 24px 0;
            display: flex;
            flex-direction: column;
            gap: 24px;
        }
        
        .message {
            display: flex;
            gap: 16px;
            max-width: 100%;
        }
        
        .avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            font-weight: 600;
            flex-shrink: 0;
        }
        
        .user .avatar {
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            color: white;
        }
        
        .assistant .avatar {
            background: #30363d;
            color: #e6edf3;
        }
        
        .content {
            flex: 1;
            min-width: 0;
        }
        
        .text {
            line-height: 1.6;
            word-wrap: break-word;
            white-space: pre-wrap;
        }
        
        .input-area {
            padding: 24px 0;
            border-top: 1px solid #30363d;
        }
        
        .input-container {
            position: relative;
            background: #0d1117;
            border: 1px solid #30363d;
            border-radius: 12px;
            overflow: hidden;
        }
        
        .input-container:focus-within {
            border-color: #7c3aed;
            box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.1);
        }
        
        .message-input {
            width: 100%;
            min-height: 48px;
            max-height: 200px;
            padding: 12px 48px 12px 16px;
            background: transparent;
            border: none;
            color: #e6edf3;
            font-size: 16px;
            line-height: 1.5;
            resize: none;
            outline: none;
            font-family: inherit;
        }
        
        .message-input::placeholder {
            color: #6e7681;
        }
        
        .send-btn {
            position: absolute;
            right: 8px;
            top: 50%;
            transform: translateY(-50%);
            width: 32px;
            height: 32px;
            border: none;
            border-radius: 6px;
            background: #7c3aed;
            color: white;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.2s;
        }
        
        .send-btn:hover:not(:disabled) {
            background: #6d28d9;
        }
        
        .send-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .typing {
            display: none;
            align-items: center;
            gap: 8px;
            color: #6e7681;
            font-size: 14px;
        }
        
        .typing-dots {
            display: flex;
            gap: 4px;
        }
        
        .dot {
            width: 4px;
            height: 4px;
            border-radius: 50%;
            background: #6e7681;
            animation: typing 1.4s infinite;
        }
        
        .dot:nth-child(2) { animation-delay: 0.2s; }
        .dot:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typing {
            0%, 60%, 100% { opacity: 0.3; }
            30% { opacity: 1; }
        }
        
        .welcome {
            text-align: center;
            padding: 48px 24px;
            color: #6e7681;
        }
        
        .welcome h2 {
            color: #e6edf3;
            margin-bottom: 8px;
            font-size: 24px;
        }
        
        .suggestions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 12px;
            margin-top: 24px;
        }
        
        .suggestion {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 12px 16px;
            cursor: pointer;
            transition: all 0.2s;
            text-align: left;
        }
        
        .suggestion:hover {
            border-color: #7c3aed;
            background: #0d1117;
        }
        
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #484f58; }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🛡️ Wazuh AI</div>
        <div class="status" id="status">Connecting...</div>
    </div>
    
    <div class="chat-container">
        <div class="messages" id="messages">
            <div class="welcome">
                <h2>Wazuh AI Threat Hunter</h2>
                <p>Analyze your security logs with AI-powered insights</p>
                <div class="suggestions">
                    <div class="suggestion" onclick="sendMessage('Show me high severity alerts')">
                        🚨 High severity alerts
                    </div>
                    <div class="suggestion" onclick="sendMessage('Find authentication failures')">
                        🔐 Authentication failures
                    </div>
                    <div class="suggestion" onclick="sendMessage('Show recent security events')">
                        📊 Recent security events
                    </div>
                    <div class="suggestion" onclick="sendMessage('Analyze network activity')">
                        🌐 Network activity
                    </div>
                </div>
            </div>
        </div>
        
        <div class="typing" id="typing">
            <div class="typing-dots">
                <div class="dot"></div>
                <div class="dot"></div>
                <div class="dot"></div>
            </div>
            AI is thinking...
        </div>
        
        <div class="input-area">
            <div class="input-container">
                <textarea 
                    id="input" 
                    class="message-input" 
                    placeholder="Ask about threats, security events, or analyze logs..."
                    rows="1"
                ></textarea>
                <button class="send-btn" id="sendBtn" onclick="sendMessage()">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
                    </svg>
                </button>
            </div>
        </div>
    </div>

    <script>
        const messages = document.getElementById('messages');
        const input = document.getElementById('input');
        const sendBtn = document.getElementById('sendBtn');
        const typing = document.getElementById('typing');
        const status = document.getElementById('status');
        
        let ws = null;
        let isConnected = false;

        function connect() {
            ws = new WebSocket(`ws://${location.hostname}:8001/ws/chat`);
            
            ws.onopen = () => {
                isConnected = true;
                status.textContent = 'Connected';
                status.style.color = '#22c55e';
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                hideTyping();
                addMessage('assistant', data.content);
            };
            
            ws.onclose = () => {
                isConnected = false;
                status.textContent = 'Disconnected';
                status.style.color = '#ef4444';
                setTimeout(connect, 3000);
            };
        }

        function addMessage(role, content) {
            const welcome = document.querySelector('.welcome');
            if (welcome) welcome.remove();
            
            const msg = document.createElement('div');
            msg.className = `message ${role}`;
            msg.innerHTML = `
                <div class="avatar">${role === 'user' ? 'You' : 'AI'}</div>
                <div class="content">
                    <div class="text">${content}</div>
                </div>
            `;
            messages.appendChild(msg);
            messages.scrollTop = messages.scrollHeight;
        }

        function showTyping() {
            typing.style.display = 'flex';
        }

        function hideTyping() {
            typing.style.display = 'none';
        }

        function sendMessage(text) {
            const message = text || input.value.trim();
            if (!message || !isConnected) return;
            
            addMessage('user', message);
            showTyping();
            
            ws.send(JSON.stringify({
                type: 'chat',
                message: message
            }));
            
            input.value = '';
            autoResize();
        }

        function autoResize() {
            input.style.height = 'auto';
            input.style.height = input.scrollHeight + 'px';
        }

        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

        input.addEventListener('input', autoResize);

        connect();
    </script>
</body>
</html>'''

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
