# 🖥️ ReconcileViz — Real-Time Responsive UI Reconciliation Engine

A production-grade, deterministic UI reconciliation engine built to synchronize and resolve responsive CSS layout conflicts across multiple simultaneous clients (Mobile, Tablet, Desktop). Built entirely with **Python, Flask, MySQL, and Vanilla Web Technologies** (HTML5, CSS3, JavaScript) and optimized for **Vercel Serverless** deployment.

---

## Table of Contents
1. [Architecture Overview](#1-architecture-overview)
2. [Deterministic State Engine & Precedence Matrix](#2-deterministic-state-engine--precedence-matrix)
3. [Key Architectural Patterns](#3-key-architectural-patterns)
4. [Environment Variables Configuration](#4-environment-variables-configuration)
5. [Local Development Setup Guide](#5-local-development-setup-guide)
6. [Project Directory Structure](#6-project-directory-structure)
7. [REST API Reference](#7-rest-api-reference)
8. [Pre-Configured Edge-Case Test Fixtures](#8-pre-configured-edge-case-test-fixtures)

---

## 1. Architecture Overview

The system follows a decoupled Single-Page Application (SPA) and REST API backend architecture, emphasizing immutable event-sourcing, deterministic conflict resolution, and real-time visualization.

### Database Data Model & Entity Structure
- **`events`**: Append-only ledger storing the raw, incoming JSON payloads of UI edits.
- **`decisions`**: The audit log recording exactly *why* the engine accepted, rejected, or overrode an event.
- **`layout_state`**: The active, current CSS state representing the "winning" styles, updated via `ON DUPLICATE KEY UPDATE` upserts.

---

## 2. Deterministic State Engine & Precedence Matrix

ReconcileViz resolves multi-device responsive CSS conflicts using a strict 3-Tier Sorting Algorithm to guarantee identical evaluation order across all execution environments.

### 3-Tier Deterministic Sorting Order
When evaluating layout conflicts for the exact same CSS selector and property, events are sorted strictly in this sequence:

1. **Device Precedence (`device_type`)**: Desktop > Tablet > Mobile. A Desktop change will automatically override a Mobile change, regardless of when it occurred.
2. **Chronology (`timestamp`)**: If the device types match, the newer timestamp wins.
3. **Lexicographical Tie-Breaker (`client_id`)**: If both device types and timestamps are perfectly identical, the lexicographical (alphabetical) Client ID breaks the tie.

### Decision Engine Outputs
- **`APPLIED`**: The CSS change was accepted and successfully updated the layout state.
- **`OVERRIDDEN`**: The change was accepted but immediately overridden by a higher-priority event.
- **`REJECTED`**: The change violated a responsive constraint (e.g., a Mobile device attempting to set a complex grid layout) or provided an invalid selector.

---

## 3. Key Architectural Patterns

- **Immutable Event Store**: Raw events are append-only. Received data is never overwritten or deleted, allowing for absolute state reconstruction.
- **Serverless-Ready Dynamic CSS**: The `/output/reconciled.css` endpoint generates the final stylesheet dynamically on-the-fly from the MySQL database, bypassing read-only filesystem restrictions on platforms like Vercel.
- **Deterministic Replay Verification**: Using `cli/replay.py`, developers can specify a historical Event ID to wipe the layout state and re-simulate the entire timeline, proving decision integrity and generating an identical CSS MD5 checksum.
- **Zero-Dependency Frontend**: The UI is a premium, monolithic interface utilizing pure HTML5, CSS variables (dark-mode tokens), and modular Vanilla JavaScript without heavy frameworks like React or Tailwind.

---

## 4. Environment Variables Configuration

> [!IMPORTANT]  
> Never commit actual secret credentials. Use the `.env` file to manage local environment secrets.

| Variable | Required | Description | Example |
| :--- | :--- | :--- | :--- |
| `DB_HOST` | Yes | Database connection host | `localhost` or `aws.rds.com` |
| `DB_USER` | Yes | Database connection user | `root` |
| `DB_PASSWORD` | Yes | Database connection password | `your_secure_password` |
| `DB_NAME` | Yes | Database schema name | `reconcileviz` |

---

## 5. Local Development Setup Guide

### Prerequisites
- Python 3.10+
- MySQL Server running locally

### Setup Steps
```bash
# 1. Clone the repository
git clone https://github.com/DineshDC2321/ReconcileViz-.git
cd ReconcileViz-

# 2. Setup environment variables
# Copy the example file and update with your MySQL credentials
cp .env.example .env

# 3. Setup Virtual Environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 4. Install Dependencies
pip install -r requirements.txt

# 5. Initialize Database & Run Test Suite
pytest backend/tests/

# 6. Load Edge-Case Fixtures
python load_fixtures.py

# 7. Start the Server
python backend/app.py
```
**The application will now be running at `http://localhost:5000`.**

---

## 6. Project Directory Structure

```text
ReconcileViz/
├── api/
│   └── index.py                # Vercel Serverless entry point
├── backend/
│   ├── database/
│   │   ├── db.py               # MySQL connection & env loader
│   │   └── schema.sql          # SQL table definitions
│   ├── engine/
│   │   ├── constraints.py      # Responsive rule blockers
│   │   ├── css_generator.py    # Database-to-CSS compiler
│   │   ├── resolver.py         # Priority & tie-breaker logic
│   │   ├── state_manager.py    # Ingestion pipeline
│   │   └── validator.py        # Input sanitation
│   ├── tests/
│   │   └── test_resolution.py  # Pytest suite
│   └── app.py                  # Flask REST API server
├── cli/
│   └── replay.py               # Time-travel deterministic debugging tool
├── fixtures/                   # JSON edge-case scenarios
├── frontend/
│   ├── css/                    # Modular CSS variables and layout
│   ├── js/                     # Modular API fetch & DOM logic
│   └── index.html              # App shell
├── .env.example                # Template configuration
├── load_fixtures.py            # Database seeder
├── requirements.txt            # Python dependencies
└── vercel.json                 # Vercel deployment routing config
```

---

## 7. REST API Reference

- **`POST /events`**  
  Ingest a raw telemetry event from a simulated client.  
  *Payload:* `{ "clientId": "desk-1", "timestamp": "ISO", "deviceType": "desktop", "changes": [...] }`

- **`GET /audit`**  
  Retrieve the complete chronological history of every decision the engine has made, used to populate the Dashboard metrics and Data Tables.

- **`GET /output/reconciled.css`**  
  Dynamically compiles the `layout_state` table into a raw, minified CSS file.

---

## 8. Pre-Configured Edge-Case Test Fixtures

| Fixture Name | Target Edge-Case Description |
| :--- | :--- |
| `client_id_tie.json` | Tests the alphabetical lexicographical tie-breaker when two devices submit at the exact same millisecond. |
| `device_conflict.json` | Verifies the strict `Desktop > Tablet > Mobile` hierarchical override system. |
| `invalid_responsive_change.json` | Tests the `constraints.py` logic (e.g., blocking a Mobile device from declaring a complex grid). |
| `out_of_order.json` | Tests timeline reconstruction when a historically older network packet arrives late to the engine. |

---

### 📄 License
Distributed under the MIT License.
