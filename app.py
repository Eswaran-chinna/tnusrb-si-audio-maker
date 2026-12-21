from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
from pydub import AudioSegment
import edge_tts
import io
import re

app = FastAPI(title="TNUSRB SI Audio Maker")
BASE = Path(__file__).parent

class RequestData(BaseModel):
    text: str = Field(min_length=1, max_length=30000)
    voice: str = "en-IN-NeerjaNeural"
    pause_seconds: int = Field(default=8, ge=0, le=60)
    rate: str = "+0%"
    filename: str = "TNUSRB_Audio"

ALLOWED_VOICES = {"en-IN-NeerjaNeural", "ta-IN-PallaviNeural"}
ALLOWED_RATES = {"-10%", "+0%", "+10%"}

async def speech_segment(text: str, voice: str, rate: str) -> AudioSegment:
    audio_bytes = io.BytesIO()
    communicate = edge_tts.Communicate(text, voice, rate=rate)

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes.write(chunk["data"])

    if not audio_bytes.getvalue():
        raise RuntimeError("The speech provider returned no audio.")

    audio_bytes.seek(0)
    return AudioSegment.from_file(audio_bytes, format="mp3")


def prepare_segments(raw_text: str):
    items = []
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")

    for raw_line in normalized.split("\n"):
        line = raw_line.strip()

        if not line:
            continue

        parts = re.split(r"(?i)(?=\banswer\s*:|பதில்\s*:)", line)

        for part in parts:
            part = part.strip()

            if not part:
                continue

            if re.match(r"(?i)^(answer\s*:|பதில்\s*:)", part):
                items.append(("answer", part))

            elif re.match(
                r"(?i)^(q\s*\d+|question\s*\d+)\s*[.\):\-]?",
                part
            ):
                items.append(("question", part))

            else:
                items.append(("text", part))

    return items


@app.post("/api/generate")
async def generate(data: RequestData):

    if data.voice not in ALLOWED_VOICES:
        raise HTTPException(400, "Choose one of the available female voices.")

    if data.rate not in ALLOWED_RATES:
        raise HTTPException(400, "Invalid speaking speed.")

    items = prepare_segments(data.text)

    if not items:
        raise HTTPException(400, "No readable text was provided.")

    try:
        combined = AudioSegment.empty()

        silence = AudioSegment.silent(
            duration=data.pause_seconds * 1000,
            frame_rate=24000
        )

        question_waiting_for_answer = False

        for kind, phrase in items:

            if kind == "question":
                question_waiting_for_answer = True

            if kind == "answer" and question_waiting_for_answer:
                if data.pause_seconds:
                    combined += silence

                question_waiting_for_answer = False

            combined += await speech_segment(
                phrase,
                data.voice,
                data.rate
            )

        output = io.BytesIO()
        combined.export(output, format="mp3", bitrate="96k")

        safe_name = (
            re.sub(r"[^a-zA-Z0-9_-]", "_", data.filename)[:60]
            or "TNUSRB_Audio"
        )

        return Response(
            output.getvalue(),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition":
                f'attachment; filename="{safe_name}.mp3"'
            }
        )

    except Exception as exc:
        raise HTTPException(
            500,
            f"Speech generation failed: {str(exc)[:240]}"
        )


app.mount("/", StaticFiles(directory=BASE, html=True), name="web")
