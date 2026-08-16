from flask import Flask, request, jsonify, send_from_directory
import os
import sys

# Ensure backend package is resolvable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.database import db
from backend.engine.state_manager import StateManager
from backend.engine.css_generator import generate_css

frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
app = Flask(__name__, static_folder=frontend_dir, static_url_path='')
state_manager = StateManager()

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/events', methods=['POST'])
def handle_event():
    data = request.json
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
        
    required_keys = ['clientId', 'timestamp', 'deviceType', 'changes']
    for key in required_keys:
        if key not in data:
            return jsonify({'error': f'Missing {key}'}), 400
            
    # Normalize event
    event = {
        'client_id': data['clientId'],
        'timestamp': data['timestamp'],
        'device_type': data['deviceType'],
        'event_json': data['changes']
    }
    
    try:
        # 1. Store raw event in DB (Audit History)
        event_id = db.insert_event(event['client_id'], event['timestamp'], event['device_type'], event['event_json'])
        event['id'] = event_id
        
        # 2. Process through Reconciliation Pipeline
        state_manager.process_event_pipeline(event, record_audit=True)
        
        return jsonify({'status': 'success', 'event_id': event_id}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/audit', methods=['GET'])
def get_audit_timeline():
    # Return the entire timeline to the frontend for visualization
    audit_logs = db.get_audit_log()
    return jsonify(audit_logs)

@app.route('/output/reconciled.css')
def get_css():
    # In a serverless environment with a read-only filesystem, 
    # we generate the CSS dynamically from the database state instead of reading from disk.
    css_output = generate_css()
    return css_output, 200, {'Content-Type': 'text/css'}

if __name__ == '__main__':
    # When running locally
    db.init_db()
    state_manager.rebuild_state_from_events()
    app.run(debug=True, port=5000)
