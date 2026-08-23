"""
attack.py
---------
This is your CONTROLLED attack simulator (runs on PC 1).

It does NOT do anything dangerous — it just sends normal HTTP POST
requests to your own FastAPI server (main.py), pretending to be an
attacker so you have realistic-looking data to demo.

Only ever point this at your own test server (TARGET_URL below).
"""

import time
import requests

# Change this to PC 2's IP address once you're testing across two machines,
# e.g. "http://192.168.1.10:8000/event"
TARGET_URL = "http://127.0.0.1:8000/event"

ATTACKER_IP = "192.168.1.20"


def send_event(event_type, username=None, severity="MEDIUM", delay=1.0):
    payload = {
        "source_ip": ATTACKER_IP,
        "event_type": event_type,
        "target": "TEST_SERVER",
        "username": username,
        "severity": severity,
    }
    response = requests.post(TARGET_URL, json=payload, timeout=5)
    print(f"[SENT] {event_type:<22} -> {response.status_code}")
    time.sleep(delay)


def run_attack_scenario():
    """Plays out one realistic, scripted attack sequence."""
    print(f"Starting controlled attack simulation against {TARGET_URL}\n")

    send_event("PORT_SCAN", severity="LOW")

    # A few failed login attempts (brute force)
    for _ in range(3):
        send_event("FAILED_LOGIN", username="admin", severity="MEDIUM")

    send_event("SUCCESS_LOGIN", username="admin", severity="HIGH")
    send_event("PRIVILEGE_ESCALATION", username="admin", severity="HIGH")
    send_event("LATERAL_MOVEMENT", username="admin", severity="HIGH")
    send_event("DATABASE_ACCESS_ATTEMPT", username="admin", severity="CRITICAL")

    print("\nAttack simulation complete. Check the dashboard!")


if __name__ == "__main__":
    run_attack_scenario()
