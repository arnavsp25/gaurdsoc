"""
app.py
------
The Streamlit live dashboard.

NEW in this version: as well as the raw event table, it now groups
events by attacker and shows the Attack Story (headline + narrative +
stage timeline) for each one, using attack_story/story.py.
"""

import sys
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# Lets this file import story.py from the sibling attack_story folder.
sys.path.append(str(Path(__file__).parent.parent / "attack_story"))
from story import group_events_by_attacker, get_attack_story  # noqa: E402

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

            st.subheader("🚨 Attack Story")
            for source_ip, attacker_events in grouped.items():
                story = get_attack_story(attacker_events)

                with st.container(border=True):
                    st.markdown(f"**{story['headline']}**  —  source: `{source_ip}`")
                    st.write(story["narrative"])
                    st.markdown(" → ".join(story["stages"]))

            st.subheader("📋 Raw Events")
            df = pd.DataFrame(events)
            st.dataframe(
                df[["timestamp", "source_ip", "event_type", "username", "severity"]],
                use_container_width=True,
                hide_index=True,
            )

    time.sleep(2)
