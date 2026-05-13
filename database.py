import sqlite3

DB_NAME = "weather.db"


def create_table():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weather_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            temperature REAL,
            humidity REAL,
            wind_speed REAL,
            recorded_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS forecast_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            forecast_date TEXT,
            high_temp REAL,
            low_temp REAL
        )
    """)

    conn.commit()
    conn.close()


def insert_weather(city, temperature, humidity, wind_speed, recorded_at):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO weather_records
        (city, temperature, humidity, wind_speed, recorded_at)
        VALUES (?, ?, ?, ?, ?)
    """, (city, temperature, humidity, wind_speed, recorded_at))

    conn.commit()
    conn.close()


def insert_forecast(city, forecast_date, high_temp, low_temp):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO forecast_records
        (city, forecast_date, high_temp, low_temp)
        VALUES (?, ?, ?, ?)
    """, (city, forecast_date, high_temp, low_temp))

    conn.commit()
    conn.close()


def view_records():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT city, temperature, humidity, wind_speed, recorded_at
        FROM weather_records
        ORDER BY recorded_at DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records


def get_weather_stats(city):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            AVG(temperature),
            MAX(temperature),
            MIN(temperature)
        FROM weather_records
        WHERE LOWER(city) = LOWER(?)
    """, (city,))

    stats = cursor.fetchone()

    conn.close()

    return stats


def compare_cities(cities):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    results = []

    for city in cities:

        cursor.execute("""
            SELECT AVG(temperature)
            FROM weather_records
            WHERE LOWER(city) = LOWER(?)
        """, (city.strip(),))

        avg_temp = cursor.fetchone()[0]

        if avg_temp is not None:

            results.append({
                "city": city.title(),
                "average_temp": avg_temp
            })

    conn.close()

    return results


def city_exists(city):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM weather_records
        WHERE LOWER(city) = LOWER(?)
    """, (city,))

    count = cursor.fetchone()[0]

    conn.close()

    return count >= 300