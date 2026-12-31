import json
import logging

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from agent.agent import chat, stream_chat
from auth.dependencies import get_current_user
from pydantic import BaseModel, Field
from security.pii_detector import anonymize_pii

app = FastAPI(title="HDFC Assistant API")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "HDFC Assistant API is running"}


@app.get("/protected")
def protected_route(user=Depends(get_current_user)):
    return {
        "message": "Authentication successful!",
        "user_id": str(user.id),
        "email": user.email
    }

@app.post("/chat/stream")
def chat_stream_endpoint(
    request: ChatRequest,
    user=Depends(get_current_user)
):
    thread_id = str(user.id)

    # One JSON object per line: {"token": ...}, then {"done": true}
    # or {"error": ...}
    def event_stream():
        try:
            masked_input = anonymize_pii(request.message)

            for token in stream_chat(masked_input, thread_id=thread_id):
                yield json.dumps({"token": token}) + "\n"

            yield json.dumps({"done": True}) + "\n"

        except Exception:
            # The 200 status is already sent, so report the error in-band
            logging.exception("Streaming chat failed")
            yield json.dumps({
                "error": "Something went wrong while processing your request."
            }) + "\n"

    return StreamingResponse(
        event_stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )


@app.post("/chat")
def chat_endpoint(
    request: ChatRequest,
    user=Depends(get_current_user)
):
    try:
        masked_input = anonymize_pii(request.message)
        response = chat(
            user_message=masked_input,
            thread_id=str(user.id)
        )

        return {
            "response": response,
            "user_id": str(user.id)
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your request."
        )