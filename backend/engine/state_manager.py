from backend.engine.validator import validate_selector
from backend.engine.constraints import check_responsive_constraint
from backend.engine.resolver import resolve_conflict
from backend.database import db
import json

class StateManager:
    def __init__(self):
        # We process events sequentially.
        pass

    def process_event_pipeline(self, event: dict, record_audit=True):
        """
        Executes the deterministic reconciliation pipeline:
        1. Validate Selector
        2. Check Responsive Constraints
        3. Conflict Detection & Resolution
        4. Apply State
        """
        event_id = event['id']
        changes = event['event_json'] if isinstance(event['event_json'], list) else json.loads(event['event_json'])

        for change in changes:
            selector = change.get('selector')
            prop = change.get('property')
            val = change.get('value')

            # 1. Validate Selector
            if not validate_selector(selector):
                if record_audit:
                    db.insert_decision(event_id, selector, prop, "REJECTED", "", "", "Selector does not exist in registered layout.")
                continue

            # 2. Responsive Constraint Check
            is_valid, constraint_reason = check_responsive_constraint(event['device_type'], prop, val)
            if not is_valid:
                if record_audit:
                    db.insert_decision(event_id, selector, prop, "REJECTED", "", "", f"Constraint Violation: {constraint_reason}")
                continue

            # 3. Conflict Detection & Resolution
            current_state_list = db.get_layout_state()
            current_state = None
            for s in current_state_list:
                if s['selector'] == selector and s['property'] == prop:
                    current_state = s
                    break

            if current_state:
                current_event = json.loads(current_state['winning_event_json'])
                should_override, reason = resolve_conflict(event, current_event)
                
                if should_override:
                    db.update_layout_state(selector, prop, val, event['client_id'], event)
                    if record_audit:
                        db.insert_decision(event_id, selector, prop, "OVERRIDDEN", val, event['client_id'], reason)
                else:
                    if record_audit:
                        db.insert_decision(event_id, selector, prop, "REJECTED", current_state['value'], current_state['winning_client_id'], reason)
            else:
                # No conflict
                db.update_layout_state(selector, prop, val, event['client_id'], event)
                if record_audit:
                    db.insert_decision(event_id, selector, prop, "APPLIED", val, event['client_id'], "Initial layout value")

    def rebuild_state_from_events(self):
        """Wipes current state/decisions and replays all events deterministically."""
        events = db.get_all_events()
        
        # Clear out state and decisions tables manually for a full rebuild
        conn = db.get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM decisions')
        cursor.execute('DELETE FROM layout_state')
        conn.commit()
        cursor.close()
        conn.close()

        for event in events:
            # Fix JSON loading for replay
            if isinstance(event['event_json'], str):
                try:
                    # check if it's already a dict/list
                    event['event_json'] = json.loads(event['event_json'])
                except:
                    pass
            self.process_event_pipeline(event, record_audit=True)
