import sqlite3
import random
import math
from datetime import datetime, timedelta

DB_NAME = "smart_house.db"
conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# Drop old tables if re-running
cur.executescript("""
DROP TABLE IF EXISTS readings;
DROP TABLE IF EXISTS actuator_events;
DROP TABLE IF EXISTS sensors;
DROP TABLE IF EXISTS devices;
""")

# 1. Create tables
cur.executescript("""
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
""")

# 2. Insert device and sensors
cur.execute("INSERT INTO devices VALUES (1, 'ESP32-SmartHouse', 'Rural Home - Durban', '2026-10-01')")

sensors = [
    (1, 'DHT11 Temp Sensor', 'Temperature', '°C', 1),
    (2, 'YL-83 Rain Sensor', 'Rain', '0/1', 1),
    (3, 'LDR Light Sensor', 'Light', 'ADC', 1)
]
cur.executemany("INSERT INTO sensors VALUES (?, ?, ?, ?, ?)", sensors)

# 3. Simulate 14 days (every 30 minutes)
start_time = datetime(2026, 10, 1, 0, 0, 0)
days = 14
steps_per_day = 48  # every 30 mins

# Rainy days (day index) and rain hours (13:00 - 16:30)
rain_days = {2, 5, 9, 12}  # 3rd, 6th, 10th, 13th of Oct
rain_hours = (13.0, 16.5)

# Track states for actuator event logging (with hysteresis)
fan_state = "OFF"
heater_state = "OFF"
window_state = "OPEN"
clothesline_state = "EXTENDED"

for d in range(days):
    for step in range(steps_per_day):
        ts = start_time + timedelta(days=d, minutes=step * 30)
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        hour = ts.hour + ts.minute / 60.0

        # --- Temperature (°C): diurnal cycle peaking ~15:00 at 30°C, low ~19°C at 03:00 ---
        temp = 24.5 + 5.5 * math.sin((hour - 9.0) / 24.0 * 2 * math.pi) + random.uniform(-0.6, 0.6)
        temp = round(temp, 1)

        # --- Rain (0/1) ---
        if d in rain_days and rain_hours[0] <= hour <= rain_hours[1]:
            rain = 1
        else:
            rain = 0

        # --- Light (ADC 0-4095): 0 at night, high during day ---
        if hour < 6.0 or hour > 18.0:
            light = random.randint(0, 150)
        else:
            day_factor = math.sin((hour - 6.0) / 12.0 * math.pi)
            light = int(2500 * day_factor + random.randint(-100, 100))
            light = max(200, min(4095, light))

        cur.execute("INSERT INTO readings (sensor_id, timestamp, value) VALUES (?, ?, ?)", (1, ts_str, temp))
        cur.execute("INSERT INTO readings (sensor_id, timestamp, value) VALUES (?, ?, ?)", (2, ts_str, rain))
        cur.execute("INSERT INTO readings (sensor_id, timestamp, value) VALUES (?, ?, ?)", (3, ts_str, light))

        # --- Actuator logic with hysteresis ---
        # Fan: ON above 27.0°C, OFF below 26.5°C
        if temp > 27.0 and fan_state == "OFF":
            fan_state = "ON"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Fan', 'ON', ts_str, f'Temp {temp}C > 27C'))
        elif temp < 26.5 and fan_state == "ON":
            fan_state = "OFF"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Fan', 'OFF', ts_str, f'Temp {temp}C < 26.5C (Idle)'))

        # Heater (Bulb): ON below 24.0°C, OFF above 24.5°C
        if temp < 24.0 and heater_state == "OFF":
            heater_state = "ON"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Heater', 'ON', ts_str, f'Temp {temp}C < 24C'))
        elif temp > 24.5 and heater_state == "ON":
            heater_state = "OFF"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Heater', 'OFF', ts_str, f'Temp {temp}C > 24.5C (Idle)'))

        # Window: CLOSED when rain=1, OPEN when rain=0
        if rain == 1 and window_state == "OPEN":
            window_state = "CLOSED"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Window', 'CLOSED', ts_str, 'Rain detected'))
        elif rain == 0 and window_state == "CLOSED":
            window_state = "OPEN"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Window', 'OPEN', ts_str, 'Weather clear'))

        # Clothesline: RETRACTED when rain=1, EXTENDED when rain=0
        if rain == 1 and clothesline_state == "EXTENDED":
            clothesline_state = "RETRACTED"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Clothesline', 'RETRACTED', ts_str, 'Rain detected'))
        elif rain == 0 and clothesline_state == "EXTENDED":
            pass
        elif rain == 0 and clothesline_state == "RETRACTED":
            clothesline_state = "EXTENDED"
            cur.execute("INSERT INTO actuator_events (device_id, actuator_name, state, timestamp, reason) VALUES (?, ?, ?, ?, ?)",
                        (1, 'Clothesline', 'EXTENDED', ts_str, 'Weather clear'))

conn.commit()
conn.close()
print("Database 'smart_house.db' created successfully with simulated data!")