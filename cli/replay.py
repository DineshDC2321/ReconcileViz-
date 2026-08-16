import os
import sys
import argparse
import hashlib

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.database import db
from backend.engine.state_manager import StateManager
from backend.engine.css_generator import generate_css

def replay_events(event_id=None):
    print("Loading event history...\n")
    
    events = db.get_all_events()
    if event_id:
        events = [e for e in events if e['id'] <= event_id]
        print(f"Replaying up to event {event_id} ({len(events)} events)...")
    else:
        print(f"Replaying {len(events)} events...")

    # Wipe and rebuild via the same engine
    sm = StateManager()
    
    # Actually just run the rebuild method logic here
    conn = db.get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM decisions')
    cursor.execute('DELETE FROM layout_state')
    conn.commit()
    cursor.close()
    conn.close()

    for e in events:
        sm.process_event_pipeline(e, record_audit=True)
        
    print("\nGenerating CSS...\n")
    css = generate_css()
    
    # Fetch current decisions to print out the timeline
    logs = db.get_audit_log()
    for log in logs:
        status = log['decision']
        reason = log['reason']
        if status == 'OVERRIDDEN':
            print(f"Conflict #{log['id']} -> Winner: {log['winning_client_id']} ({reason})")
        elif status == 'REJECTED':
            print(f"Conflict #{log['id']} -> Rejected ({reason})")
        elif status == 'APPLIED':
            print(f"Action #{log['id']} -> Applied ({reason})")

    # Hash the CSS
    css_hash = hashlib.md5(css.encode('utf-8')).hexdigest()
    
    print("\nReplay completed.")
    print("-------------------------")
    print(css)
    print("-------------------------")
    print(f"CSS Hash: {css_hash}")
    
    # We could theoretically read the on-disk css and compare
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'output', 'reconciled.css'))
    if os.path.exists(output_path):
        with open(output_path, 'r') as f:
            disk_css = f.read()
            disk_hash = hashlib.md5(disk_css.encode('utf-8')).hexdigest()
        
        print("\nVerification:")
        print(f"Original CSS hash: {disk_hash}")
        print(f"Replay CSS hash:   {css_hash}")
        if disk_hash == css_hash:
            print("\n[OK] VERIFIED (Idempotent)")
        else:
            print("\n[FAIL] MISMATCH DETECTED")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Deterministic Replay Engine")
    parser.add_argument("--event-id", type=int, help="Event ID to replay up to")
    args = parser.parse_args()
    
    replay_events(args.event_id)
