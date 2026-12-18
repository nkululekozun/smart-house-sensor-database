CREATE TABLE devices (
    device_id INTEGER PRIMARY KEY,
    device_name TEXT NOT NULL,
    location TEXT NOT NULL,
    installation_date TEXT NOT NULL
);

CREATE TABLE sensors (
    sensor_id INTEGER PRIMARY KEY,
    sensor_name TEXT NOT NULL,
    sensor_type TEXT NOT NULL,
    unit TEXT NOT NULL,
    device_id INTEGER NOT NULL,
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
);

CREATE TABLE readings (
    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    value REAL NOT NULL,
    FOREIGN KEY (sensor_id) REFERENCES sensors(sensor_id)
);

CREATE TABLE actuator_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    actuator_name TEXT NOT NULL,
    state TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    reason TEXT,
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
);