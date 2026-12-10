from fastapi import FastAPI
from pydantic import BaseModel
from pymongo import MongoClient
import os
from datetime import datetime, timezone

app = FastAPI()
client = MongoClient(os.getenv("MONGO_URI"))
db = client["intersafe"]

class E(BaseModel):
    device_id: str
    event_type: str
    url: str = ""
    severity: str = "low"
    details: dict = {}

@app.post("/api/telemetry")
def ingest(e: E):
    d = e.dict()
    d["created_at"] = datetime.now(timezone.utc).isoformat()
    db.telemetry_events.insert_one(d)
    return {"ok": True}

@app.get("/api/telemetry")
def lst(limit: int = 50):
    return list(db.telemetry_events.find({}, {"_id": 0}).sort("created_at", -1).limit(limit))