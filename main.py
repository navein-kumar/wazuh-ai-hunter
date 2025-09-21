#!/usr/bin/env python3
import json
import os
from datetime import datetime
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import asyncio

# Try to import AI libraries
try:
    from langchain_community.vectorstores import FAISS
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_ollama import ChatOllama
    from langchain.chains import ConversationalRetrievalChain
    from langchain.schema import Document, SystemMessage, HumanMessage
    AI_AVAILABLE = True
    print("✅ AI libraries loaded successfully")
except ImportError as e:
    AI_AVAILABLE = False
    print(f"⚠️ AI libraries not available: {e}")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

qa_chain = None
logs_loaded = 0

def load_logs():
    logs = []
    log_paths = [
        "/root/nginxproxy/wazuh_docker/single-node/wazuh_logs/alerts/alerts.json",
        "/root/nginxproxy/wazuh_docker/single-node/wazuh_logs/alerts/alerts.log"
    ]
    
    for log_path in log_paths:
        if os.path.exists(log_path):
            print(f"📖 Loading: {log_path}")
            try:
                with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        if line.strip():
                            try:
                                logs.append(json.loads(line))
                            except:
                                continue
            except Exception as e:
                print(f"⚠️ Error loading {log_path}: {e}")
    
    print(f"✅ Loaded {len(logs)} logs total")
    return logs

def setup_ai():
    global qa_chain, logs_loaded
    
    if not AI_AVAILABLE:
        print("❌ AI libraries not available")
        return False
    
    try:
        print("🔄 Setting up AI system...")
        logs = load_logs()
        logs_loaded = len(logs)
        
        if not logs:
            print("❌ No logs found")
            return False
        
        print("📦 Creating embeddings...")
        embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        print("📄 Processing documents...")
        documents = []
        for log in logs[:1000]:  # Limit to first 1000 logs for faster startup
            doc_text = json.dumps(log) if isinstance(log, dict) else str(log)
            documents.append(Document(page_content=doc_text))
        
        print("🗂️ Creating vector store...")
        vectorstore = FAISS.from_documents(documents, embedding_model)
        
        print("🤖 Connecting to Ollama...")
        llm = ChatOllama(
            model="gpt-oss:120b-cloud",
            base_url="http://localhost:11434"
        )
        
        print("🔗 Creating QA chain...")
        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=llm, 
            retriever=vectorstore.as_retriever(search_kwargs={"k": 3})
        )
        
        print("✅ AI system ready!")
        return True
        
    except Exception as e:
        print(f"❌ Error setting up AI: {e}")
        return False

@app.get("/api/health")
async def health():
    return {
        "status": "healthy", 
        "ai_available": AI_AVAILABLE,
        "ai_ready": qa_chain is not None,
        "logs_loaded": logs_loaded
    }

@app.websocket("/ws/chat")
async def chat(websocket: WebSocket):
    await websocket.accept()
    
    # Send welcome message
    if qa_chain:
        welcome = f"🛡️ Wazuh AI ready! Analyzed {logs_loaded:,} security events. Ask about threats, alerts, or security patterns."
    else:
        welcome = "🔄 Backend connected! AI system is starting up..."
    
    await websocket.send_json({"role": "assistant", "content": welcome})
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "chat":
                query = message_data.get("message", "")
                
                if qa_chain:
                    try:
                        print(f"🧠 Processing query: {query[:50]}...")
                        
                        # Use the AI system
                        response = qa_chain.invoke({
                            "question": query, 
                            "chat_history": []
                        })
                        
                        answer = response.get("answer", "").strip()
                        if not answer:
                            answer = "I couldn't find relevant information in the security logs for your query."
                        
                        await websocket.send_json({
                            "role": "assistant",
                            "content": answer,
                            "timestamp": datetime.now().isoformat()
                        })
                        
                    except Exception as e:
                        error_msg = f"Error processing query: {str(e)}"
                        print(f"❌ {error_msg}")
                        await websocket.send_json({
                            "role": "assistant",
                            "content": f"⚠️ {error_msg}",
                            "timestamp": datetime.now().isoformat()
                        })
                else:
                    # Fallback response
                    await websocket.send_json({
                        "role": "assistant",
                        "content": f"🔄 AI system is still loading. Your query: '{query}' will be processed once ready.",
                        "timestamp": datetime.now().isoformat()
                    })
                    
    except Exception as e:
        print(f"WebSocket error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Wazuh AI Backend...")
    
    # Setup AI in background
    import threading
    ai_thread = threading.Thread(target=setup_ai, daemon=True)
    ai_thread.start()
    
    # Start server
    uvicorn.run(app, host="0.0.0.0", port=8001)
