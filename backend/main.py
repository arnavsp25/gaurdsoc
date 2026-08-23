"""
main.py
-------
This is the "target" server — the one that PC 1 (the attacker simulator)
sends requests to. This is what a real security product would call a
"telemetry ingestion endpoint": something that receives events and logs them.

Run this on PC 2 (or on the same laptop as PC 1 while you're first testing).
"""

from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import init_db, insert_event, get_all_events

app = FastAPI(title="GuardSOC Target Server")

# Allows the Streamlit dashboard (running on a different port) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SecurityEvent(BaseModel):
    """Defines exactly what a single event looks like.
    FastAPI automatically validates incoming JSON against this shape."""
    source_ip: str
    event_type: str          # e.g. PORT_SCAN, FAILED_LOGIN, SUCCESS_LOGIN, PRIVILEGE_ESCALATION
    target: str = "TEST_SERVER"
    username: str | None = None
    severity: str = "MEDIUM"


@app.on_event("startup")
def on_startup():
    """Runs once when the server starts — makes sure the DB table exists."""
    init_db()


@app.post("/event")
def receive_event(event: SecurityEvent):
    """This is the endpoint PC 1 sends attack traffic to."""
    record = event.model_dump()
    record["timestamp"] = datetime.now(timezone.utc).isoformat()
    insert_event(record)
    return {"status": "stored", "event": record}


@app.get("/events")
def list_events():
    """The dashboard polls this endpoint to show live events."""
    return get_all_events()


@app.get("/")
def health_check():
    return {"status": "GuardSOC target server is running"}
