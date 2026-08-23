"""
app.py
------
The Streamlit live dashboard.

NEW in this version: alongside Attack Story, each attacker now also gets
an Attacker DNA card showing their behavioural fingerprint and how
closely it matches a known attack pattern.
"""

import sys
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# Lets this file import from the sibling attack_story / attacker_dna folders.
sys.path.append(str(Path(__file__).parent.parent / "attack_story"))
sys.path.append(str(Path(__file__).parent.parent / "attacker_dna"))
from story import group_events_by_attacker, get_attack_story  # noqa: E402
from dna import get_dna_profile  # noqa: E402

API_URL = "http://127.0.0.1:8000/events"

st.set_page_config(page_title="GuardSOC", layout="wide")
st.title("🛡️ GuardSOC — Live Events")

placeholder = st.empty()

while True:
    try:
        events = requests.get(API_URL, timeout=5).json()
    except requests.exceptions.RequestException:
        placeholder.error("Can't reach the backend. Is main.py running?")
        time.sleep(2)
        continue

    with placeholder.container():
        if not events:
            st.info("No events yet. Run attack_simulator/attack.py to generate some.")
        else:
            grouped = group_events_by_attacker(events)

            for source_ip, attacker_events in grouped.items():
                story = get_attack_story(attacker_events)
                dna = get_dna_profile(attacker_events)

                with st.container(border=True):
                    st.markdown(f"**{story['headline']}**  —  source: `{source_ip}`")
                    st.write(story["narrative"])
                    st.markdown(" → ".join(story["stages"]))

                    st.markdown("---")
                    st.markdown("🧬 **Attacker DNA**")

                    col1, col2 = st.columns([2, 1])
                    with col1:
                        for feature, count in dna["features"].items():
                            label = feature.replace("_", " ").title()
                            st.progress(min(count / 10, 1.0), text=f"{label}: {count}")
                    with col2:
                        st.metric(
                            "Closest known pattern",
                            dna["best_match"],
                            f"{dna['similarity_percent']}% match",
                        )

            st.subheader("📋 Raw Events")
            df = pd.DataFrame(events)
            st.dataframe(
                df[["timestamp", "source_ip", "event_type", "username", "severity"]],
                use_container_width=True,
                hide_index=True,
            )

    time.sleep(2)
