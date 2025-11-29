from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from main import run_mindpulse

app = FastAPI()

# 🚨 CORS: allow all origins (development ke liye)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # sab localhost ports allowed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    emotion: str

@app.get("/")
def root():
    return {"status": "MindPulse API running"}

@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    state = run_mindpulse(req.message)

    # Kabhi-kabhi run_mindpulse sirf string de deta hai
    if isinstance(state, str):
        return ChatResponse(reply=state, emotion="neutral")

    # Normal case: dict with reply + emotion
    return ChatResponse(
        reply=state.get("reply", "I'm here with you."),
        emotion=state.get("emotion", "neutral"),
    )
