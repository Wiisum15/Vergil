from vergil_agent import run_turn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from storage import init_db
from pydantic import BaseModel

app = FastAPI()

init_db()

conversation_history = []

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest):

    response, sources = run_turn(conversation_history, request.message)

    return {"reply" : response,
            "sources" : sources}

app.mount("/", StaticFiles(directory="interface", html=True))