# Smart House Sensor Data Logger (SQLite)

Database project analysing 14 days of simulated sensor and actuator data from an ESP32-based Smart House system.

> **Note:** Data is **simulated** using a Python generator following the ESP32 control rules:
> - Fan ON above 27°C, OFF below 26.5°C
> - Heater ON below 24°C, OFF above 24.5°C
> - Rain closes the window and retracts the clothesline
> - LDR measures day/night light levels (ADC 0–4095)

## Database Schema
- **devices**: ESP32 controller location & installation date
- **sensors**: DHT11 (Temperature), YL-83 (Rain), LDR (Light)
- **readings**: time-series sensor measurements
- **actuator_events**: Fan, Heater, Window, Clothesline state logs

## How to Run
1. Run `uv run python generate_data.py` to create `smart_house.db`.
2. Open `smart_house.db` in **DB Browser for SQLite**.
3. Run the queries in `queries.sql` inside the **Execute SQL** tab.
4. View the query result screenshots in the `screenshots/` folder.

## Key SQL Queries Demonstrated
- Daily average, minimum, and maximum temperature
- Temperature readings exceeding 27°C
- Fan and heater activation counts per day
- Rain detection correlated with window closure
- Hottest hours of the day
- Day vs Night light levels (LDR)
- Day-over-day temperature change using `LAG()` window function
- Rain duration per day
- Average temperature when Fan was ON vs OFF
- Summary count of all actuator events

## Skills Demonstrated
- Relational database design & normalisation
- SQLite schema creation and foreign key relationships
- Aggregations (`AVG`, `MAX`, `MIN`, `COUNT`, `GROUP BY`)
- SQL window functions (`LAG()`)
- Python data simulation and SQLite integration
- Data analysis and documentation