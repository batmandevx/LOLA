# Lola Voice AI Backend

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import asyncio
import json
import base64
import tempfile
import os
import wave
import struct

# Initialize FastAPI
app = FastAPI(title="Lola Voice AI Agent")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import our modules
from knowledge_base import KnowledgeBase
from tools import LolaTools
from llm_brain import LolaBrain
from stt_engine import STTEngine
from tts_engine import TTSEngine, MultilingualTTS

# Initialize components
knowledge_base = KnowledgeBase()
tools = LolaTools()
brain = LolaBrain(knowledge_base, tools)
stt = STTEngine()
tts = MultilingualTTS()

class ConnectionManager:
    """Manage WebSocket connections"""
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def send_json(self, websocket: WebSocket, data: dict):
        await websocket.send_json(data)

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Lola Voice AI Agent Backend", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy", "components": {
        "stt": stt.is_ready(),
        "tts": tts.is_ready(),
        "llm": brain.is_ready()
    }}

@app.websocket("/ws/voice")
async def voice_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time voice communication"""
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await manager.send_json(websocket, {
            "type": "status",
            "status": "connected",
            "message": "Connected to Lola. Start speaking!"
        })
        
        while True:
            # Receive audio data or text
            data = await websocket.receive_json()
            
            if data["type"] == "audio":
                # Process audio through STT
                await manager.send_json(websocket, {"type": "status", "status": "listening"})
                print("[Server] Received audio chunk, transcribing...")
                
                audio_bytes = base64.b64decode(data["audio"])
                transcript = await stt.transcribe(audio_bytes)
                
                if transcript:
                    # Post-process transcription to fix common errors
                    text = transcript.replace("Roller", "Lola").replace("roller", "Lola")
                    text = text.replace("Vector", "Vectone").replace("vector", "Vectone")
                    text = text.replace("Victone", "Vectone").replace("victone", "Vectone")
                    text = text.replace("Google", "Lola").replace("google", "Lola")
                    
                    await manager.send_json(websocket, {
                        "type": "transcript",
                        "text": text
                    })
                    
                    # Process with LLM
                    await manager.send_json(websocket, {"type": "status", "status": "thinking"})
                    response = await brain.process(text)
                    
                    await manager.send_json(websocket, {
                        "type": "response",
                        "text": response["text"],
                        "tool_used": response.get("tool_used"),
                        "tool_result": response.get("tool_result")
                    })
                    
                    # Generate TTS audio
                    await manager.send_json(websocket, {"type": "status", "status": "speaking"})
                    audio_response = await tts.synthesize(response["text"])
                    
                    await manager.send_json(websocket, {
                        "type": "audio_response",
                        "audio": base64.b64encode(audio_response).decode(),
                        "text": response["text"],  # Send text for frontend fallback
                        "format": "mp3"  # Changed to mp3 per previous fix
                    })
                    
                    await manager.send_json(websocket, {"type": "status", "status": "idle"})
            
            elif data["type"] == "text":
                # Direct text input (for testing)
                await manager.send_json(websocket, {"type": "status", "status": "thinking"})
                response = await brain.process(data["text"])
                
                await manager.send_json(websocket, {
                    "type": "response",
                    "text": response["text"],
                    "tool_used": response.get("tool_used"),
                    "tool_result": response.get("tool_result")
                })
                
                # Generate TTS
                await manager.send_json(websocket, {"type": "status", "status": "speaking"})
                audio_response = await tts.synthesize(response["text"])
                
                await manager.send_json(websocket, {
                    "type": "audio_response",
                    "audio": base64.b64encode(audio_response).decode(),
                    "text": response["text"],
                    "format": "mp3"
                })
                
                await manager.send_json(websocket, {"type": "status", "status": "idle"})
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        await manager.send_json(websocket, {
            "type": "error",
            "message": str(e)
        })
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
