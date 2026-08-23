# GuardSOC — Phase 1 Setup Guide

This gets you to the first milestone from the plan:
**PC 1 (attacker) → PC 2 (FastAPI target) → SQLite → live Streamlit dashboard.**

## 0. One-time setup (do this once, on the machine running the backend)

1. Install Python 3.10+ from python.org if you don't have it.
2. Open a terminal in the `GuardSOC` folder.
3. Create a virtual environment and activate it:
   ```
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
4. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```

## 1. Start the backend (this is "PC 2" — the target)

In a terminal, from the `GuardSOC/backend` folder:
```
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
- `--host 0.0.0.0` means other machines on your network can reach it (important for the real 2-PC demo later).
- Leave this terminal running. Open `http://127.0.0.1:8000` in a browser — you should see
  `{"status": "GuardSOC target server is running"}`. That means it's alive.

## 2. Start the dashboard

In a **second terminal**, from the `GuardSOC/dashboard` folder:
```
streamlit run app.py
```
This opens a browser tab showing "No events yet." That's expected — you haven't attacked anything yet.

## 3. Run the attack simulator

In a **third terminal**, from the `GuardSOC/attack_simulator` folder:
```
python attack.py
```
Watch the terminal — it prints each event as it sends it. Now switch back to the Streamlit tab:
the events should appear within ~2 seconds (it polls automatically). That's your live pipeline working.

## 4. Testing across two real laptops (once step 1-3 works on one machine)

1. Find PC 2's local IP address (Windows: `ipconfig`, Mac/Linux: `ifconfig` or `ip addr`) — something like `192.168.1.10`.
2. Make sure both laptops are on the same Wi-Fi network.
3. On PC 1, edit `attack_simulator/attack.py` and change:
   ```python
   TARGET_URL = "http://192.168.1.10:8000/event"
   ```
   (use PC 2's actual IP)
4. Run the backend + dashboard on PC 2 as above, then run `attack.py` on PC 1.

## Troubleshooting

- **"Connection refused" from attack.py** → the backend isn't running, or you're using the wrong IP/port.
- **Dashboard says "Can't reach the backend"** → same as above — check `main.py` is running and the URL in `dashboard/app.py` matches.
- **Firewall blocking PC 1 → PC 2** → temporarily allow Python/port 8000 through Windows Firewall on PC 2, or just demo on one laptop with everything running locally if the campus wifi blocks device-to-device traffic (common on venue wifi — worth testing this in advance).

## What's next (don't build yet — just so you know where this goes)

Once this works, Phase 3 (Member 1) will read from `get_all_events()` in `database.py`,
group them by `source_ip`, and turn the sequence into the Attack Story. Nothing above needs
to change for that — this foundation is what everyone else builds on top of.
