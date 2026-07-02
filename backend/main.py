from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse
import uvicorn

from services.stt import transcribe
from services.tts import synthesize
from agents.agent import get_response

load_dotenv()

app = FastAPI(title="Voice Agent Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_AUDIO_SIZE = 10 * 1024 * 1024


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred. Please try again later."},
    )


def _handle_service_error(e: Exception):
    if isinstance(e, ValueError):
        raise HTTPException(status_code=400, detail=str(e))
    if isinstance(e, RuntimeError):
        raise HTTPException(status_code=500, detail=str(e))
    raise


async def _read_audio(audio: UploadFile) -> bytes:
    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="Audio file is empty")
    if len(data) > MAX_AUDIO_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"Audio file too large. Maximum size is {MAX_AUDIO_SIZE // (1024 * 1024)}MB.",
        )
    return data


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "1.0.0",
    }


@app.post("/transcribe")
async def transcribe_endpoint(audio: UploadFile = File(...)):
    audio_bytes = await _read_audio(audio)
    try:
        text = transcribe(audio_bytes)
    except (ValueError, RuntimeError) as e:
        _handle_service_error(e)
    return {"text": text}


@app.post("/chat")
async def chat_endpoint(message: dict):
    user_text = message.get("message", "")
    if not user_text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    try:
        response_text = get_response(user_text)
    except (ValueError, RuntimeError) as e:
        _handle_service_error(e)
    return {"response": response_text}


@app.post("/speak")
async def speak_endpoint(data: dict):
    text = data.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    try:
        audio_bytes = synthesize(text)
    except (ValueError, RuntimeError) as e:
        _handle_service_error(e)
    return Response(content=audio_bytes, media_type="audio/mpeg")


@app.post("/voice")
async def voice_endpoint(audio: UploadFile = File(...)):
    audio_bytes = await _read_audio(audio)
    try:
        text = transcribe(audio_bytes)
        response_text = get_response(text)
        audio_bytes = synthesize(response_text)
    except (ValueError, RuntimeError) as e:
        _handle_service_error(e)
    return Response(content=audio_bytes, media_type="audio/mpeg")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
