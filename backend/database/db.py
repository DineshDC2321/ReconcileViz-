import mysql.connector
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load local .env file if it exists (ignored in Vercel)
load_dotenv()

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

# Database connection details with fallbacks
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "Dinesh@2006")
DB_NAME = os.environ.get("DB_NAME", "reconcileviz")

def get_connection(with_db=True):
    config = {
        "host": DB_HOST,
        "user": DB_USER,
        "password": DB_PASSWORD,
    }
    if with_db:
        config["database"] = DB_NAME
    return mysql.connector.connect(**config)

def get_db():
    return get_connection(with_db=True)

def init_db():
    # Connect without DB first to create it
    conn = get_connection(with_db=False)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.commit()
    cursor.close()
    conn.close()

    # Now connect with DB to run schema
    conn = get_db()
    cursor = conn.cursor()
    with open(SCHEMA_PATH, 'r') as f:
        sql_script = f.read()
        
    # mysql-connector doesn't have an executescript, so we execute statements individually
    statements = sql_script.split(';')
    for statement in statements:
        if statement.strip():
            cursor.execute(statement)
    conn.commit()
    cursor.close()
    conn.close()

def clear_db():
    conn = get_connection(with_db=False)
    cursor = conn.cursor()
    cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
    conn.commit()
    cursor.close()
    conn.close()
    init_db()

def insert_event(client_id, timestamp, device_type, event_json):
    conn = get_db()
    cursor = conn.cursor()
    received_at = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO events (client_id, timestamp, device_type, event_json, received_at)
        VALUES (%s, %s, %s, %s, %s)
    ''', (client_id, timestamp, device_type, json.dumps(event_json), received_at))
    event_id = cursor.lastrowid
    conn.commit()
    cursor.close()
    conn.close()
    return event_id

def insert_decision(event_id, selector, property_name, decision, final_value, winning_client_id, reason):
    conn = get_db()
    cursor = conn.cursor()
    resolved_at = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO decisions (event_id, selector, property, decision, final_value, winning_client_id, reason, resolved_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ''', (event_id, selector, property_name, decision, final_value, winning_client_id, reason, resolved_at))
    conn.commit()
    cursor.close()
    conn.close()

def update_layout_state(selector, property_name, value, winning_client_id, winning_event_json):
    conn = get_db()
    cursor = conn.cursor()
    updated_at = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO layout_state (selector, property, value, winning_client_id, winning_event_json, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            value=%s,
            winning_client_id=%s,
            winning_event_json=%s,
            updated_at=%s
    ''', (selector, property_name, value, winning_client_id, json.dumps(winning_event_json), updated_at,
          value, winning_client_id, json.dumps(winning_event_json), updated_at))
    conn.commit()
    cursor.close()
    conn.close()

def get_all_events():
    conn = get_db()
    # dictionary=True acts like sqlite3.Row
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM events ORDER BY id ASC')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def get_layout_state():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM layout_state')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def get_audit_log():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT d.id, d.event_id, e.client_id as event_client_id, e.device_type, e.timestamp,
               d.selector, d.property, d.decision, d.final_value, d.winning_client_id, d.reason, d.resolved_at
        FROM decisions d
        JOIN events e ON d.event_id = e.id
        ORDER BY d.id ASC
    ''')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows
