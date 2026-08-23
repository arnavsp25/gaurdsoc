"""
dna.py
------
This is the "Attacker DNA" module.

Idea: instead of identifying an attacker by IP (which they can change),
we describe them by BEHAVIOUR — how many of each type of action they
performed. Two attackers with different IPs but similar behaviour
counts get flagged as "likely the same technique."

We turn behaviour into a list of numbers (a "vector"), then use cosine
similarity — a standard, simple way to measure how similar two vectors
are, regardless of their exact scale. This is genuinely how real
similarity/recommendation systems work, just at a small scale.
"""

import json
import math
from pathlib import Path

# The fixed order of features every vector uses. Order matters — it must
# be the same every time, or comparisons become meaningless.
FEATURE_ORDER = [
    "port_scans",
    "failed_logins",
    "success_logins",
    "privilege_escalations",
    "lateral_movements",
    "database_attempts",
]

# Maps raw event_type strings to which feature they count towards.
EVENT_TO_FEATURE = {
    "PORT_SCAN": "port_scans",
    "FAILED_LOGIN": "failed_logins",
    "SUCCESS_LOGIN": "success_logins",
    "PRIVILEGE_ESCALATION": "privilege_escalations",
    "LATERAL_MOVEMENT": "lateral_movements",
    "DATABASE_ACCESS_ATTEMPT": "database_attempts",
}

PROFILES_PATH = Path(__file__).parent / "known_profiles.json"


def extract_features(attacker_events):
    """Counts how many of each event type this attacker performed."""
    counts = {feature: 0 for feature in FEATURE_ORDER}
    for event in attacker_events:
        feature = EVENT_TO_FEATURE.get(event["event_type"])
        if feature:
            counts[feature] += 1
    return counts


def to_vector(feature_counts):
    """Converts the {name: count} dict into a plain ordered list of numbers,
    e.g. {"port_scans": 1, "failed_logins": 3, ...} -> [1, 3, ...]"""
    return [feature_counts[f] for f in FEATURE_ORDER]


def cosine_similarity(vec_a, vec_b):
    """Returns a score from 0 to 1 for how similar two vectors' DIRECTIONS
    are (not their exact magnitude) — 1 means identical pattern shape,
    0 means completely unrelated. Written from scratch, no extra
    libraries needed, so nothing new to install."""
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    magnitude_a = math.sqrt(sum(a * a for a in vec_a))
    magnitude_b = math.sqrt(sum(b * b for b in vec_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def load_known_profiles():
    """Loads the small library of pre-seeded 'known attack pattern'
    profiles from known_profiles.json."""
    with open(PROFILES_PATH) as f:
        return json.load(f)


def get_dna_profile(attacker_events):
    """The main function everything else calls.
    Input: list of raw event dicts for ONE attacker.
    Output: dict with the feature counts, vector, and the closest-matching
    known profile with a similarity percentage."""
    features = extract_features(attacker_events)
    vector = to_vector(features)

    known_profiles = load_known_profiles()

    best_match_name = None
    best_score = -1.0
    for profile in known_profiles:
        score = cosine_similarity(vector, profile["vector"])
        if score > best_score:
            best_score = score
            best_match_name = profile["name"]

    return {
        "features": features,
        "vector": vector,
        "best_match": best_match_name,
        "similarity_percent": round(best_score * 100, 1),
    }
