from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import ChatRequest, ChatResponse
from .storage import init_db, new_conversation_id, add_message, get_history
from .gemini import generate_reply, AIProviderError

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="AI Assistant TJ API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"])

@app.get("/")
def root():
    return {"service": "AI Assistant TJ API", "status": "ok", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "AI Assistant TJ API"}

@app.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    cid = req.conversation_id or new_conversation_id()
    history = get_history(cid, req.user_id)
    try:
        reply = generate_reply(req.mode, req.language, history, req.message)
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    add_message(cid, req.user_id, "user", req.message)
    add_message(cid, req.user_id, "model", reply)
    return ChatResponse(conversation_id=cid, reply=reply, mode=req.mode)
