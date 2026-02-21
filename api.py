from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

class Telemetry(BaseModel):
    hr: int
    spo2: int
    lat: float
    lon: float
    sos_alert: bool = False
    image_b64: str = ""
    notes: str = "" # NEW: Catches the voice-dictated notes!

@app.post("/telemetry")
async def update_telemetry(data: Telemetry):
    with open("telemetry.json", "w") as f:
        json.dump(data.model_dump(), f)
    return {"status": "success"}