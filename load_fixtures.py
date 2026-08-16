import os
import json
import sys
import glob

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from backend.database import db
from backend.engine.state_manager import StateManager
from backend.engine.css_generator import generate_css

def load_fixtures():
    print("Clearing database...")
    db.init_db()
    db.clear_db()

    fixtures_dir = os.path.join(os.path.dirname(__file__), 'fixtures')
    json_files = glob.glob(os.path.join(fixtures_dir, '*.json'))
    
    events_to_process = []
    
    for f_path in json_files:
        with open(f_path, 'r') as f:
            data = json.load(f)
            events_to_process.extend(data)
            
    # Process through pipeline
    sm = StateManager()
    
    for idx, e in enumerate(events_to_process):
        # Insert raw event
        event_id = db.insert_event(e['clientId'], e['timestamp'], e['deviceType'], e['changes'])
        
        # Normalize keys for the pipeline
        event = {
            'id': event_id,
            'client_id': e['clientId'],
            'timestamp': e['timestamp'],
            'device_type': e['deviceType'],
            'event_json': e['changes']
        }
        
        sm.process_event_pipeline(event, record_audit=True)
        
    print(f"Loaded {len(events_to_process)} events from {len(json_files)} fixtures.")
    
    css = generate_css()
    output_path = os.path.join(os.path.dirname(__file__), 'output', 'reconciled.css')
    with open(output_path, 'w') as f:
        f.write(css)
    print("Generated initial CSS.")

if __name__ == '__main__':
    load_fixtures()
