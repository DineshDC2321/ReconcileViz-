# Real-Time Responsive UI Reconciliation Engine

A system designed to synchronize and resolve UI state conflicts in real-time when multiple devices (mobile, tablet, desktop) edit the same responsive layout simultaneously.

## Features
- Flask-based HTTP API.
- Vanilla JS/HTML5 local UI editor with periodic CSS reloading.
- SQLite database for persistent events and audit logs.
- Deterministic conflict resolution based on device hierarchy (Desktop > Tablet > Mobile), timestamp, and client ID.
- Prevention of responsive design violations (e.g. fixed grid on mobile).

## Prerequisites
- Python 3.8+

## Setup & Run
1. Create a virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Mac/Linux:
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Flask server:
   ```bash
   python app.py
   ```
4. Open the UI Editor:
   Navigate to `http://localhost:5000` in multiple browser windows to simulate different clients.

## Conflict Resolution Strategy
The engine applies the following deterministic rules to incoming events targeting the same selector and property:
1. **Device Priority**: Desktop changes always override Tablet and Mobile. Tablet overrides Mobile.
2. **Timestamp**: If devices have equal priority, the most recent change wins.
3. **Lexicographical Client ID**: If events occurred at the exact same timestamp, the lower Client ID (alphabetically) wins.

Changes are also validated against constraints (e.g., rejecting fixed-width grids from mobile devices or invalid selectors).

## Testing
Run the Pytest suite to verify the resolution strategies against edge cases:
```bash
pytest tests/
```

## CLI Tools
You can inspect the audit log and replay state via the command line.

**View Audit Log:**
```bash
python cli.py audit
# Filter by a specific event ID:
python cli.py audit --event-id 1
```

**Replay Events:**
```bash
# Replay all events to see final state and CSS
python cli.py replay
# Replay up to a specific event ID
python cli.py replay --event-id 5
```
