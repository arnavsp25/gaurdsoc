"""
story.py
--------
This is the "Attack Story" module.

Job: take a pile of raw events for one attacker and turn them into a
short, readable narrative + a step-by-step timeline — the way a human
analyst would summarize "what actually happened."

We're doing this with simple RULES (if this event type happened, call
it this stage) rather than AI for now. This is deliberate:
- It's fast to build and always works.
- It never "goes down" during your demo if wifi/API dies.
- You can swap in an LLM call later without changing anything else,
  since everything downstream just expects a list of stage names.
"""

from collections import defaultdict

# Maps a raw event_type (as sent by attack.py) to a human-friendly stage name.
STAGE_NAMES = {
    "PORT_SCAN": "Network Scan",
    "FAILED_LOGIN": "Brute Force Attempt",
    "SUCCESS_LOGIN": "Account Compromise",
    "PRIVILEGE_ESCALATION": "Privilege Escalation",
    "LATERAL_MOVEMENT": "Lateral Movement",
    "DATABASE_ACCESS_ATTEMPT": "Database Access Attempt",
}

# A short, plain-English sentence template used to build the narrative.
STAGE_SENTENCES = {
    "Network Scan": "scanned the network for open ports",
    "Brute Force Attempt": "attempted multiple login passwords",
    "Account Compromise": "successfully logged into an account",
    "Privilege Escalation": "escalated to higher privileges",
    "Lateral Movement": "began moving to other systems on the network",
    "Database Access Attempt": "attempted to access the database",
}


def group_events_by_attacker(events):
    """Takes the flat list of events from the database and groups them
    by source_ip, so each attacker's activity is bundled together.
    Events are sorted oldest-first within each group (natural attack order)."""
    grouped = defaultdict(list)
    for event in events:
        grouped[event["source_ip"]].append(event)

    for ip in grouped:
        grouped[ip].sort(key=lambda e: e["timestamp"])

    return dict(grouped)


def build_stage_sequence(attacker_events):
    """Converts a list of raw events into an ordered list of unique stages,
    e.g. 3 FAILED_LOGIN events collapse into one 'Brute Force Attempt' stage,
    but the order they first appeared in is preserved."""
    stages = []
    for event in attacker_events:
        stage = STAGE_NAMES.get(event["event_type"], event["event_type"])
        if not stages or stages[-1] != stage:
            stages.append(stage)
    return stages


def generate_narrative(stages):
    """Turns a list of stages into one readable paragraph."""
    if not stages:
        return "No significant activity detected yet."

    sentences = [STAGE_SENTENCES.get(stage, stage.lower()) for stage in stages]

    if len(sentences) == 1:
        return f"The attacker {sentences[0]}."

    narrative = "The attacker " + sentences[0]
    for s in sentences[1:-1]:
        narrative += f", then {s}"
    narrative += f", and finally {sentences[-1]}."
    return narrative


def classify_attack(stages):
    """A very simple headline classifier — just pattern matching on
    which stages are present. Good enough for an MVP; feel free to
    add more categories as you go."""
    if "Database Access Attempt" in stages:
        return "POSSIBLE DATA BREACH ATTEMPT"
    if "Privilege Escalation" in stages:
        return "POSSIBLE CREDENTIAL-BASED ATTACK"
    if "Account Compromise" in stages:
        return "SUSPICIOUS LOGIN ACTIVITY"
    if "Brute Force Attempt" in stages:
        return "BRUTE FORCE ATTEMPT DETECTED"
    return "RECONNAISSANCE ACTIVITY"


def get_attack_story(attacker_events):
    """The main function everything else calls.
    Input: list of raw event dicts for ONE attacker.
    Output: a dict with the headline, stage timeline, and narrative text."""
    stages = build_stage_sequence(attacker_events)
    return {
        "headline": classify_attack(stages),
        "stages": stages,
        "narrative": generate_narrative(stages),
        "event_count": len(attacker_events),
    }
