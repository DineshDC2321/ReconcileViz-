import pytest
import os
import json
import sys

# Ensure backend package is resolvable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.database import db
from backend.engine.state_manager import StateManager

@pytest.fixture(autouse=True)
def setup_teardown():
    """Initialize and clear the database before and after each test."""
    db.init_db()
    db.clear_db()
    yield
    db.clear_db()

def load_fixture(filename):
    filepath = os.path.join(os.path.dirname(__file__), '..', '..', 'fixtures', filename)
    with open(filepath, 'r') as f:
        return json.load(f)

def process_events(events):
    sm = StateManager()
    for e in events:
        event_id = db.insert_event(e['clientId'], e['timestamp'], e['deviceType'], e['changes'])
        event = {
            'id': event_id,
            'client_id': e['clientId'],
            'timestamp': e['timestamp'],
            'device_type': e['deviceType'],
            'event_json': e['changes']
        }
        sm.process_event_pipeline(event, record_audit=True)

def test_device_conflict():
    events = load_fixture('device_conflict.json')
    process_events(events)
    
    state = db.get_layout_state()
    # The desktop client (client-a) should win despite the timestamp being older than mobile
    assert len(state) == 1
    assert state[0]['value'] == "1fr 1fr 1fr"
    assert state[0]['winning_client_id'] == "client-a"

def test_client_id_tiebreaker():
    events = load_fixture('client_id_tie.json')
    process_events(events)
    
    state = db.get_layout_state()
    # Exact same device priority and timestamp. client-a comes before client-z alphabetically
    assert len(state) == 1
    assert state[0]['value'] == "20px"
    assert state[0]['winning_client_id'] == "client-a"

def test_out_of_order():
    events = load_fixture('out_of_order.json')
    process_events(events)
    
    state = db.get_layout_state()
    # client-3 came in first with newer timestamp, client-1 and client-2 are older and should be rejected
    assert len(state) == 1
    assert state[0]['value'] == "3px solid blue"
    assert state[0]['winning_client_id'] == "client-3"

def test_invalid_selector():
    events = load_fixture('invalid_selector.json')
    process_events(events)
    
    state = db.get_layout_state()
    # Should be rejected
    assert len(state) == 0
    
    logs = db.get_audit_log()
    assert len(logs) == 1
    assert logs[0]['decision'] == "REJECTED"
    assert "Selector does not exist" in logs[0]['reason']

def test_invalid_responsive_change():
    events = load_fixture('invalid_responsive_change.json')
    process_events(events)
    
    state = db.get_layout_state()
    # Mobile device trying to set a fixed multi-column grid layout, should be rejected
    assert len(state) == 0
    
    logs = db.get_audit_log()
    assert len(logs) == 1
    assert logs[0]['decision'] == "REJECTED"
    assert "Width exceeds mobile viewport bounds" in logs[0]['reason']

def test_same_device_timestamp():
    events = load_fixture('same_device_timestamp.json')
    process_events(events)
    
    state = db.get_layout_state()
    # tablet-b wins due to newer timestamp
    assert len(state) == 1
    assert state[0]['value'] == "red"
    assert state[0]['winning_client_id'] == "tablet-b"
