CREATE TABLE IF NOT EXISTS events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    timestamp VARCHAR(255) NOT NULL,
    device_type VARCHAR(255) NOT NULL,
    event_json TEXT NOT NULL,
    received_at VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS decisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    selector VARCHAR(255) NOT NULL,
    property VARCHAR(255) NOT NULL,
    decision VARCHAR(255) NOT NULL,
    final_value VARCHAR(255) NOT NULL,
    winning_client_id VARCHAR(255),
    reason TEXT NOT NULL,
    resolved_at VARCHAR(255) NOT NULL,
    FOREIGN KEY(event_id) REFERENCES events(id)
);

CREATE TABLE IF NOT EXISTS layout_state (
    id INT AUTO_INCREMENT PRIMARY KEY,
    selector VARCHAR(255) NOT NULL,
    property VARCHAR(255) NOT NULL,
    value VARCHAR(255) NOT NULL,
    winning_client_id VARCHAR(255) NOT NULL,
    winning_event_json TEXT NOT NULL,
    updated_at VARCHAR(255) NOT NULL,
    UNIQUE(selector, property)
);
