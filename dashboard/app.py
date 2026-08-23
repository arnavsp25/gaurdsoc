"""
app.py
------
The Streamlit live dashboard. Run this on whichever machine you want
to watch the demo on (usually PC 2, next to the server).

It just polls GET /events on the backend every couple of seconds
and re-renders the table. Nothing fancy yet -- that's Phase 8.
"""

import time
import pandas as pd
import requests
import streamlit as st

# Change this if the backend is running on a different machine.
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
            df = pd.DataFrame(events)
            st.metric("Total events", len(df))
            st.dataframe(
                df[["timestamp", "source_ip", "event_type", "username", "severity"]],
                use_container_width=True,
                hide_index=True,
            )

    time.sleep(2)
