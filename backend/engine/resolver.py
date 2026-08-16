from datetime import datetime

DEVICE_PRIORITY = {
    'desktop': 3,
    'tablet': 2,
    'mobile': 1
}

def parse_iso_time(ts_str: str):
    try:
        return datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
    except Exception:
        # Fallback if invalid
        return datetime.min

def resolve_conflict(new_event: dict, current_winning_event: dict) -> tuple[bool, str]:
    """
    Determines if new_event should override current_winning_event.
    Returns (should_override, reason)
    """
    if current_winning_event is None:
        return True, "Initial value"

    dev_new = new_event['device_type'].lower()
    dev_cur = current_winning_event['device_type'].lower()
    
    p1 = DEVICE_PRIORITY.get(dev_new, 0)
    p2 = DEVICE_PRIORITY.get(dev_cur, 0)

    if p1 > p2:
        return True, f"Device Priority: {dev_new.upper()} > {dev_cur.upper()}"
    elif p1 < p2:
        return False, f"Device Priority: {dev_new.upper()} < {dev_cur.upper()}"

    # Same device priority, check timestamp
    t1 = parse_iso_time(new_event['timestamp'])
    t2 = parse_iso_time(current_winning_event['timestamp'])

    if t1 > t2:
        return True, f"Timestamp: Newer event wins (Same device)"
    elif t1 < t2:
        return False, f"Timestamp: Older event loses (Same device)"

    # Identical timestamps, lexicographical clientId tiebreaker
    c1 = new_event['client_id']
    c2 = current_winning_event['client_id']

    if c1 < c2:
        return True, f"Tiebreaker: Client '{c1}' < '{c2}'"
    elif c1 > c2:
        return False, f"Tiebreaker: Client '{c1}' > '{c2}'"
        
    return False, "Identical events"
